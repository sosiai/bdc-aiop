"""
RabbitMQ Result 消费者

消费 ocr.result 队列，处理 Worker 回传的结果
"""
import asyncio
import json
import logging
from typing import Any

import aio_pika
from aio_pika.abc import AbstractIncomingMessage
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.db import get_db_session
from app.core.archive_client import archive_client
from app import crud
from app.models import SubtaskStatus, OcrResult, OcrSubtask, TemplateVersion
from app.events import event_bus, TaskProgressEvent, EventType
from sqlalchemy import select

logger = logging.getLogger(__name__)


class ResultConsumer:
    """OCR Result 队列消费者"""

    def __init__(self):
        self._connection: aio_pika.Connection | None = None
        self._channel: aio_pika.Channel | None = None
        self._queue: aio_pika.Queue | None = None
        self._running = False

    async def connect(self) -> None:
        """连接 RabbitMQ"""
        self._connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
        self._channel = await self._connection.channel()
        await self._channel.set_qos(prefetch_count=10)
        logger.info("Result Consumer: RabbitMQ 连接成功")

    async def disconnect(self) -> None:
        """断开 RabbitMQ 连接"""
        self._running = False
        if self._connection and not self._connection.is_closed:
            await self._connection.close()
            self._connection = None
            self._channel = None
        logger.info("Result Consumer: RabbitMQ 连接已关闭")

    async def start_consuming(self) -> None:
        """开始消费"""
        if not self._channel:
            await self.connect()

        self._queue = await self._channel.declare_queue(
            settings.OCR_QUEUE_RESULT,
            durable=True,
        )

        self._running = True
        logger.info(f"Result Consumer: 开始消费队列: {settings.OCR_QUEUE_RESULT}")
        await self._queue.consume(self._process_message, no_ack=False)

    async def _process_message(self, message: AbstractIncomingMessage) -> None:
        """处理接收到的消息"""
        try:
            body = json.loads(message.body.decode())
            payload = body.get("payload", {})

            subtask_id = payload.get("subtask_id")
            task_id = payload.get("task_id")
            status = payload.get("status")
            ocr_result_json = payload.get("ocr_result_json")
            processing_time_ms = payload.get("processing_time_ms")
            error_message = payload.get("error_message")

            logger.info(
                f"Result Consumer: 收到结果: subtask_id={subtask_id}, status={status}"
            )

            if not subtask_id or not status:
                logger.warning(f"Result Consumer: 无效的消息格式: {payload}")
                await message.ack()
                return

            # 处理结果
            await self._handle_result(
                subtask_id=int(subtask_id),
                task_id=int(task_id) if task_id else 0,
                status=status,
                ocr_result_json=ocr_result_json,
                processing_time_ms=processing_time_ms,
                error_message=error_message,
            )

            await message.ack()
            logger.info(f"Result Consumer: 处理完成: subtask_id={subtask_id}")

        except json.JSONDecodeError as e:
            logger.error(f"Result Consumer: 消息解析失败: {e}")
            await message.reject(requeue=False)
        except Exception as e:
            logger.error(f"Result Consumer: 处理异常: {e}")
            await message.reject(requeue=True)  # 重新入队，稍后重试

    async def _handle_result(
        self,
        subtask_id: int,
        task_id: int,
        status: str,
        ocr_result_json: dict[str, Any] | None = None,
        processing_time_ms: int | None = None,
        error_message: str | None = None,
    ) -> None:
        """处理 OCR 结果"""
        async with get_db_session() as session:
            subtask, task = await crud.update_subtask_from_worker_result(
                session=session,
                subtask_id=subtask_id,
                status=status,
                result_json=ocr_result_json,
                error_message=error_message,
                processing_time_ms=processing_time_ms,
                archive_client=archive_client,
            )

            if subtask:
                logger.info(
                    f"Result Consumer: 子任务 {subtask_id} 已更新: "
                    f"status={subtask.status}, "
                    f"task_status={task.status if task else 'N/A'}"
                )

                # 发布任务进度事件
                if task:
                    progress_event = TaskProgressEvent(
                        event_type=EventType.TASK_PROGRESS,
                        task_id=task.id,
                        progress=task.progress or 0.0,
                        completed_count=task.completed_count or 0,
                        failed_count=task.failed_count or 0,
                        total_count=task.total_count or 0,
                        status=task.status.value if hasattr(task.status, 'value') else str(task.status),
                    )
                    await event_bus.publish_task_progress(progress_event)

                # 自动调用字段映射引擎解析 OCR 结果
                if status == "SUCCESS" and ocr_result_json:
                    try:
                        # 查询刚创建的 OcrResult
                        result_record = await session.execute(
                            select(OcrResult).where(OcrResult.subtask_id == subtask_id)
                        )
                        ocr_result = result_record.scalar_one_or_none()

                        if ocr_result:
                            # 获取模板 ID（从 template_version_id 获取 template_id）
                            template_id = None
                            if subtask.template_version_id:
                                version_record = await session.execute(
                                    select(TemplateVersion).where(
                                        TemplateVersion.id == subtask.template_version_id
                                    )
                                )
                                version = version_record.scalar_one_or_none()
                                if version:
                                    template_id = version.template_id

                            logger.info(
                                f"Result Consumer: 开始解析 OCR 结果: "
                                f"ocr_result_id={ocr_result.id}, template_id={template_id}"
                            )

                            # 调用字段映射引擎
                            fields, unions = await crud.parse_and_merge_ocr_result(
                                session=session,
                                ocr_result_id=ocr_result.id,
                                ocr_json=ocr_result_json,
                                template_id=template_id,
                            )

                            # 更新解析状态
                            ocr_result.parse_status = "completed"
                            await session.flush()

                            logger.info(
                                f"Result Consumer: OCR 结果解析完成: "
                                f"fields={len(fields)}, unions={len(unions)}"
                            )
                    except Exception as e:
                        logger.error(f"Result Consumer: OCR 结果解析失败: {e}")
                        # 标记解析失败（不影响主任务状态）
                        if ocr_result:
                            ocr_result.parse_status = "failed"
                            ocr_result.parse_error = str(e)
                            await session.flush()
            else:
                logger.warning(f"Result Consumer: 子任务 {subtask_id} 不存在")


# 全局 Result 消费者实例
result_consumer = ResultConsumer()


async def start_result_consumer() -> None:
    """启动 Result 消费者（后台任务）"""
    await result_consumer.connect()
    await result_consumer.start_consuming()
    logger.info("Result Consumer: 已启动")


async def stop_result_consumer() -> None:
    """停止 Result 消费者"""
    await result_consumer.disconnect()
    logger.info("Result Consumer: 已停止")


# ─────────────────────────────────────────────────────────────────────────────
# Topic Exchange 消费者（兼容 bdc_ocr_v1.7 外部 OCR Flow 结果格式）
# ─────────────────────────────────────────────────────────────────────────────

def _parse_imgno(imgno: str) -> dict:
    """
    解析 imgno 格式：{business_id}_{dyid}_{img_type}-{img_batch}

    例如：BIZ-123_123121_xfwqz-1
    返回：{"business_id": "BIZ-123", "dyid": "123121", "img_type": "xfwqz", "img_batch": 1}
    """
    raw = (imgno or "").strip()
    if not raw:
        raise ValueError("imgno 为空")
    if "-" not in raw:
        raise ValueError("imgno 缺少批次分隔符 '-'")

    prefix, batch_str = raw.rsplit("-", 1)
    parts = prefix.rsplit("_", 2)
    if len(parts) < 3:
        raise ValueError(f"imgno 格式应为 business_id_dyid_imgtype-batch，got: {raw}")

    business_id = parts[0]
    dyid = parts[1]
    img_type = parts[2]

    if not business_id or not img_type:
        raise ValueError(f"imgno 中 business_id/img_type 不能为空: {raw}")
    try:
        img_batch = int(batch_str)
    except (TypeError, ValueError) as e:
        raise ValueError(f"img_batch 不是整数: {batch_str}") from e
    if img_batch <= 0:
        raise ValueError(f"img_batch 必须大于 0: {img_batch}")

    return {
        "business_id": business_id,
        "dyid": dyid,
        "img_type": img_type,
        "img_batch": img_batch,
    }


class TopicResultConsumer:
    """
    兼容 bdc_ocr_v1.7 外部 OCR Flow 结果的 topic exchange 消费者。

    消费 bdc.dpclean.ocr.res.topic exchange（routing_key=#），
    消息格式：
        {
            "instanceId": "...",
            "responseData": [
                {
                    "serviceType": "scriptTask",
                    "status": "COMPLETE",
                    "responseData": "{\"ocr_result_json\":\"...\",\"img_type\":\"xfwqz\",
                                      \"imgno\":\"BIZ-1_dyid_xfwqz-1\"}"
                }
            ]
        }
    """

    def __init__(self):
        self._connection: aio_pika.Connection | None = None
        self._channel: aio_pika.Channel | None = None
        self._running = False

    async def connect(self) -> None:
        self._connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
        self._channel = await self._connection.channel()
        await self._channel.set_qos(prefetch_count=10)
        logger.info("Topic Result Consumer: RabbitMQ 连接成功")

    async def disconnect(self) -> None:
        self._running = False
        if self._connection and not self._connection.is_closed:
            await self._connection.close()
            self._connection = None
            self._channel = None
        logger.info("Topic Result Consumer: RabbitMQ 连接已关闭")

    async def start_consuming(self) -> None:
        if not self._channel:
            await self.connect()

        exchange = await self._channel.declare_exchange(
            settings.OCR_TOPIC_EXCHANGE,
            aio_pika.ExchangeType.TOPIC,
            durable=True,
        )
        queue = await self._channel.declare_queue(
            settings.OCR_TOPIC_RESULT_QUEUE,
            durable=True,
        )
        await queue.bind(exchange, routing_key="#")

        self._running = True
        logger.info(
            f"Topic Result Consumer: 开始消费 exchange={settings.OCR_TOPIC_EXCHANGE}, "
            f"queue={settings.OCR_TOPIC_RESULT_QUEUE}"
        )
        await queue.consume(self._process_message, no_ack=False)

    async def _process_message(self, message: AbstractIncomingMessage) -> None:
        try:
            body = json.loads(message.body.decode())
            await self._handle_topic_result(body)
            await message.ack()
        except json.JSONDecodeError as e:
            logger.error(f"Topic Consumer: 消息解析失败: {e}")
            await message.reject(requeue=False)
        except Exception as e:
            logger.error(f"Topic Consumer: 处理异常: {e}", exc_info=True)
            await message.reject(requeue=True)

    async def _handle_topic_result(self, body: dict) -> None:
        """处理 bdc_ocr_v1.7 格式的 OCR 结果消息"""
        # 提取 scriptTask 节点
        script_task = self._extract_script_task(body)
        if not script_task:
            logger.warning(f"Topic Consumer: 未找到 scriptTask 节点")
            return

        raw_payload = script_task.get("responseData")
        if not raw_payload:
            logger.warning("Topic Consumer: scriptTask.responseData 为空")
            return

        payload = raw_payload if isinstance(raw_payload, dict) else json.loads(raw_payload)
        imgno = payload.get("imgno")
        ocr_result_json = payload.get("ocr_result_json")

        if not imgno:
            logger.error(f"Topic Consumer: 消息缺少 imgno: {payload}")
            return
        if not ocr_result_json:
            logger.warning(f"Topic Consumer: ocr_result_json 为空: imgno={imgno}")
            return

        try:
            parsed = _parse_imgno(str(imgno))
        except ValueError as e:
            logger.error(f"Topic Consumer: imgno 解析失败: imgno={imgno}, error={e}")
            return

        business_id = parsed["business_id"]

        # 根据 business_id 查找匹配的 OcrSubtask（状态为 PROCESSING，imgno 匹配）
        async with get_db_session() as session:
            result = await session.execute(
                select(OcrSubtask).where(
                    OcrSubtask.imgno == str(imgno),
                    OcrSubtask.status == SubtaskStatus.PROCESSING,
                )
            )
            subtask = result.scalar_one_or_none()

            if not subtask:
                # 退一步：按 business_id 查找最近的 PROCESSING 子任务
                result = await session.execute(
                    select(OcrSubtask)
                    .where(
                        OcrSubtask.business_id == business_id,
                        OcrSubtask.status == SubtaskStatus.PROCESSING,
                    )
                    .order_by(OcrSubtask.id.desc())
                    .limit(1)
                )
                subtask = result.scalar_one_or_none()

            if not subtask:
                logger.warning(
                    f"Topic Consumer: 未找到匹配子任务: imgno={imgno}, business_id={business_id}"
                )
                return

            result_json = ocr_result_json if isinstance(ocr_result_json, dict) else json.loads(ocr_result_json)

            await self._handle_result(
                subtask_id=subtask.id,
                task_id=subtask.task_id or 0,
                status="SUCCESS",
                ocr_result_json=result_json,
            )

    async def _handle_result(
        self,
        subtask_id: int,
        task_id: int,
        status: str,
        ocr_result_json: dict[str, Any] | None = None,
        error_message: str | None = None,
    ) -> None:
        """复用主消费者的结果处理逻辑"""
        async with get_db_session() as session:
            subtask, task = await crud.update_subtask_from_worker_result(
                session=session,
                subtask_id=subtask_id,
                status=status,
                result_json=ocr_result_json,
                error_message=error_message,
                archive_client=archive_client,
            )
            if subtask and task:
                from app.events import event_bus, TaskProgressEvent, EventType
                progress_event = TaskProgressEvent(
                    event_type=EventType.TASK_PROGRESS,
                    task_id=task.id,
                    progress=task.progress or 0.0,
                    completed_count=task.completed_count or 0,
                    failed_count=task.failed_count or 0,
                    total_count=task.total_count or 0,
                    status=task.status.value if hasattr(task.status, "value") else str(task.status),
                )
                await event_bus.publish_task_progress(progress_event)

                if status == "SUCCESS" and ocr_result_json:
                    try:
                        result_record = await session.execute(
                            select(OcrResult).where(OcrResult.subtask_id == subtask_id)
                        )
                        ocr_result = result_record.scalar_one_or_none()
                        if ocr_result:
                            template_id = None
                            if subtask.template_version_id:
                                ver = await session.execute(
                                    select(TemplateVersion).where(
                                        TemplateVersion.id == subtask.template_version_id
                                    )
                                )
                                version = ver.scalar_one_or_none()
                                if version:
                                    template_id = version.template_id
                            await crud.parse_and_merge_ocr_result(
                                session=session,
                                ocr_result_id=ocr_result.id,
                                ocr_json=ocr_result_json,
                                template_id=template_id,
                            )
                            ocr_result.parse_status = "completed"
                            await session.flush()
                    except Exception as e:
                        logger.error(f"Topic Consumer: OCR 结果解析失败: {e}", exc_info=True)

    @staticmethod
    def _extract_script_task(msg: dict) -> dict | None:
        response_data = msg.get("responseData")
        if not isinstance(response_data, list):
            return None
        for item in response_data:
            if isinstance(item, dict) and item.get("serviceType") == "scriptTask" and item.get("status") == "COMPLETE":
                return item
        return None


# 全局 Topic 消费者实例
topic_result_consumer = TopicResultConsumer()


async def start_topic_result_consumer() -> None:
    """启动 topic exchange 结果消费者（后台任务）"""
    await topic_result_consumer.connect()
    await topic_result_consumer.start_consuming()
    logger.info("Topic Result Consumer: 已启动")


async def stop_topic_result_consumer() -> None:
    """停止 topic exchange 结果消费者"""
    await topic_result_consumer.disconnect()
    logger.info("Topic Result Consumer: 已停止")
