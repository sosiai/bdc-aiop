"""
OCR 处理器

核心处理逻辑
"""
import json
import time
import uuid
from datetime import datetime, timezone
from typing import Any

import aio_pika
from aio_pika import Message

from worker.core.config import settings
from worker.core.db import db
from worker.ollama import get_ocr_client, OCRError, OCRTimeoutError
from worker.ollama.http_client import get_http_ocr_client


def _chunked(items: list, size: int) -> list[list]:
    """将列表分片为多个子列表"""
    return [items[i : i + size] for i in range(0, len(items), size)]


class ResultPublisher:
    """MQ 结果发布器"""

    def __init__(self):
        self._connection: aio_pika.Connection | None = None
        self._channel: aio_pika.Channel | None = None
        self._exchange: aio_pika.Exchange | None = None

    async def connect(self) -> None:
        """连接 RabbitMQ"""
        if self._connection is None or self._connection.is_closed:
            self._connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
            self._channel = await self._connection.channel()
            # 声明与 Producer 相同的交换机
            self._exchange = await self._channel.declare_exchange(
                "bdc_ocr",
                aio_pika.ExchangeType.DIRECT,
                durable=True,
            )

    async def disconnect(self) -> None:
        """断开 RabbitMQ 连接"""
        if self._connection and not self._connection.is_closed:
            await self._connection.close()
            self._connection = None
            self._channel = None

    async def publish_result(
        self,
        subtask_id: int,
        task_id: int,
        status: str,
        result_json: dict[str, Any] | None = None,
        processing_time_ms: int | None = None,
        error_message: str | None = None,
    ) -> str:
        """
        发布 OCR 结果到 MQ 队列

        Args:
            subtask_id: 子任务ID
            task_id: 主任务ID
            status: 处理状态 SUCCESS/FAILED
            result_json: OCR 结果 JSON
            processing_time_ms: 处理耗时
            error_message: 错误信息

        Returns:
            message_id: 消息唯一ID
        """
        await self.connect()

        message_id = str(uuid.uuid4())
        timestamp = datetime.now(timezone.utc).isoformat()

        payload = {
            "subtask_id": subtask_id,
            "task_id": task_id,
            "status": status,
            "ocr_result_json": result_json,
            "processing_time_ms": processing_time_ms,
            "error_message": error_message,
        }

        message_body = {
            "message_id": message_id,
            "message_type": "RESULT",
            "timestamp": timestamp,
            "payload": payload,
        }

        queue = await self._channel.declare_queue(
            settings.OCR_QUEUE_RESULT,
            durable=True,
        )

        await queue.bind(
            self._exchange,
            routing_key=settings.OCR_QUEUE_RESULT,
        )

        await self._exchange.publish(
            Message(
                body=json.dumps(message_body, ensure_ascii=False).encode(),
                content_type="application/json",
                message_id=message_id,
            ),
            routing_key=settings.OCR_QUEUE_RESULT,
        )

        return message_id


result_publisher = ResultPublisher()


class OCRProcessor:
    """OCR 处理器"""

    @staticmethod
    def _merge_batch_results(batch_results: list[dict]) -> dict:
        """
        合并多批次 OCR 结果

        - dict 键：后者覆盖前者
        - list 键（如权利人信息数组）：拼接
        """
        if not batch_results:
            return {}
        if len(batch_results) == 1:
            return batch_results[0]

        merged: dict = {}
        for result in batch_results:
            if not isinstance(result, dict):
                continue
            for key, value in result.items():
                if key in merged and isinstance(merged[key], list) and isinstance(value, list):
                    merged[key].extend(value)
                else:
                    merged[key] = value
        return merged

    async def process_task(self, payload: dict[str, Any]) -> None:
        """
        处理 OCR 任务

        Args:
            payload: MQ 消息 payload，支持两种模式：

                Ollama 模式 (model_provider=ollama):
                {
                    "task_id": ...,
                    "subtask_id": ...,
                    "file_paths": [...],
                    "model_provider": "ollama",
                    "ollama_config": {
                        "model_name": "qwen2-vl",
                        "system_prompt": "...",
                        "user_prompt": "...",
                        "timeout": 120
                    }
                }

                OCR Flow 模式 (model_provider=internal):
                {
                    "task_id": ...,
                    "subtask_id": ...,
                    "file_paths": [...],
                    "model_provider": "internal",
                    "img_type": "CONTRACT",
                    "ocr_flow_config": {
                        "api_url": "http://...",
                        "bearer_token": "...",
                        "flow_id": "...",
                        "timeout": 60,
                        "max_retries": 3,
                        "system_env": {...}
                    }
                }
        """
        subtask_id = int(payload["subtask_id"])
        task_id = int(payload.get("task_id", 0))
        file_paths = payload.get("file_paths", [])
        model_provider = payload.get("model_provider", "ollama")
        img_type = payload.get("img_type", "DEFAULT")

        start_time = time.time()

        # 获取重试次数
        row = await db.fetchrow(
            "SELECT retry_count FROM bdc_ocr_subtask WHERE id = $1", subtask_id
        )
        retry_count = row["retry_count"] or 0 if row else 0

        # 根据 model_provider 获取对应的 OCR 客户端
        if model_provider == "internal":
            # OCR Flow 模式
            ocr_flow_config = payload.get("ocr_flow_config", {})
            if not ocr_flow_config.get("api_url"):
                raise OCRError("OCR Flow 配置缺少 api_url")

            ocr_client = get_http_ocr_client(
                api_url=ocr_flow_config.get("api_url", ""),
                bearer_token=ocr_flow_config.get("bearer_token", ""),
                flow_id=ocr_flow_config.get("flow_id", ""),
                timeout=ocr_flow_config.get("timeout", 60),
                max_retries=ocr_flow_config.get("max_retries", 3),
                retry_delay=2,
                system_env=ocr_flow_config.get("system_env"),
                heartbeat_enabled=ocr_flow_config.get("heartbeat_enabled", False),
                heartbeat_url=ocr_flow_config.get("heartbeat_url", ""),
            )
        else:
            # Ollama 模式（默认）
            ollama_config = payload.get("ollama_config", {})
            ocr_client = get_ocr_client(model_provider)

        last_error = None
        max_retries = settings.OCR_MAX_RETRIES

        # 按档案类型差异化配置（Feature 4）
        per_type_config = payload.get("ocr_processing_config", {})
        max_imgs = int(per_type_config.get("max_imgs_per_request", settings.OCR_MAX_IMGS_PER_REQUEST))

        # 批次图片分片（Feature 3）
        need_chunking = len(file_paths) > max_imgs
        chunks = _chunked(file_paths, max_imgs) if need_chunking else [file_paths]

        for attempt in range(retry_count, max_retries):
            try:
                batch_results: list[dict] = []

                for chunk in chunks:
                    if model_provider == "internal":
                        # OCR Flow 模式调用
                        ocr_result = await ocr_client.recognize(
                            image_paths=chunk,
                            img_uuid=None,
                            img_type=img_type,
                        )
                    else:
                        # Ollama 模式调用
                        ollama_config = payload.get("ollama_config", {})
                        ocr_result = await ocr_client.recognize(
                            image_paths=chunk,
                            system_prompt=ollama_config.get("system_prompt", ""),
                            user_prompt=ollama_config.get("user_prompt", ""),
                            model_name=ollama_config.get("model_name", "qwen2-vl"),
                        )
                    if isinstance(ocr_result, dict):
                        batch_results.append(ocr_result)

                # 合并多批次结果
                merged_result = self._merge_batch_results(batch_results) if need_chunking else (batch_results[0] if batch_results else {})

                processing_time_ms = int((time.time() - start_time) * 1000)

                # 通过 MQ 发布成功结果
                await result_publisher.publish_result(
                    subtask_id=subtask_id,
                    task_id=task_id,
                    status="SUCCESS",
                    result_json=merged_result,
                    processing_time_ms=processing_time_ms,
                )
                return

            except OCRTimeoutError as e:
                last_error = str(e)
            except OCRError as e:
                last_error = str(e)
            except Exception as e:
                last_error = f"未知错误: {str(e)}"

            retry_count = attempt + 1
            await db.execute(
                """
                UPDATE bdc_ocr_subtask
                SET retry_count = $1, error_message = $2
                WHERE id = $3
                """,
                retry_count,
                f"重试 {retry_count}/{max_retries}: {last_error}",
                subtask_id,
            )

        # 超过最大重试次数，发布失败结果
        processing_time_ms = int((time.time() - start_time) * 1000)
        await result_publisher.publish_result(
            subtask_id=subtask_id,
            task_id=task_id,
            status="FAILED",
            error_message=f"超过最大重试次数. 最后错误: {last_error}",
            processing_time_ms=processing_time_ms,
        )


ocr_processor = OCRProcessor()
