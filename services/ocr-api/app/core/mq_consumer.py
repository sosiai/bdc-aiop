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
from app.models import SubtaskStatus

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
