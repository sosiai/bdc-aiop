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
from app.models import SubtaskStatus, OcrResult, TemplateVersion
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
