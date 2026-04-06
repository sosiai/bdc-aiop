"""
RabbitMQ 消费者

从 RabbitMQ 队列消费 OCR 任务
"""
import asyncio
import json
import logging
from typing import Optional

import aio_pika
from aio_pika.abc import AbstractIncomingMessage

from worker.core.config import settings
from worker.processor import ocr_processor

logger = logging.getLogger(__name__)


class OCRError(Exception):
    """OCR 处理错误"""
    pass


class OCRTimeoutError(OCRError):
    """OCR 超时错误"""
    pass


class RabbitMQConsumer:
    """RabbitMQ 消费者"""

    def __init__(self):
        self._connection: Optional[aio_pika.Connection] = None
        self._channel: Optional[aio_pika.Channel] = None
        self._queues = [
            settings.OCR_QUEUE_HIGH,
            settings.OCR_QUEUE_NORMAL,
            settings.OCR_QUEUE_LOW,
        ]
        # 每个 task_id 对应的信号量
        self._task_semaphores: dict[int, asyncio.Semaphore] = {}
        self._semaphore_lock = asyncio.Lock()

    async def _get_task_semaphore(self, task_id: int, concurrency: int) -> asyncio.Semaphore:
        """
        获取或创建指定 task_id 的信号量

        Args:
            task_id: 任务ID
            concurrency: 并发数上限

        Returns:
            asyncio.Semaphore: 该任务的信号量
        """
        async with self._semaphore_lock:
            if task_id not in self._task_semaphores:
                self._task_semaphores[task_id] = asyncio.Semaphore(concurrency)
                logger.info(f"为任务 {task_id} 创建信号量，并发数={concurrency}")
            return self._task_semaphores[task_id]

    async def connect(self) -> None:
        """建立 RabbitMQ 连接"""
        self._connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
        self._channel = await self._connection.channel()
        await self._channel.set_qos(prefetch_count=1)
        logger.info("RabbitMQ 连接成功")

    async def disconnect(self) -> None:
        """关闭 RabbitMQ 连接"""
        if self._connection and not self._connection.is_closed:
            await self._connection.close()
            self._connection = None
            self._channel = None
            self._task_semaphores.clear()
            logger.info("RabbitMQ 连接已关闭")

    async def start_consuming(self) -> None:
        """开始消费消息"""
        if not self._channel:
            await self.connect()

        for queue_name in self._queues:
            queue = await self._channel.declare_queue(
                queue_name,
                durable=True,
                arguments={
                    "x-dead-letter-exchange": "",
                    "x-dead-letter-routing-key": settings.OCR_QUEUE_DLQ,
                    "x-message-ttl": 86400000,  # 24小时
                },
            )
            await queue.consume(self._process_message, no_ack=False)
            logger.info(f"开始消费队列: {queue_name}")

    async def _process_message(self, message: AbstractIncomingMessage) -> None:
        """处理接收到的消息"""
        try:
            body = json.loads(message.body.decode())
            payload = body.get("payload", {})

            task_id = int(payload.get("task_id", 0))
            subtask_id = payload.get("subtask_id")

            # 从 payload 获取并发数，默认为 5
            concurrency = payload.get("concurrency", 5)

            logger.info(
                f"收到任务: subtask_id={subtask_id}, task_id={task_id}, "
                f"concurrency={concurrency}, queue={message.routing_key}"
            )

            # 获取该任务的信号量并等待获取许可
            semaphore = await self._get_task_semaphore(task_id, concurrency)

            async with semaphore:
                try:
                    await ocr_processor.process_task(payload)
                    await message.ack()
                    logger.info(f"任务完成: subtask_id={subtask_id}")
                except Exception as e:
                    logger.error(f"任务处理异常: {e}")
                    await message.reject(requeue=True)  # 重试

        except json.JSONDecodeError as e:
            logger.error(f"消息解析失败: {e}")
            await message.reject(requeue=False)
        except Exception as e:
            logger.error(f"消息处理异常: {e}")
            await message.reject(requeue=False)


consumer = RabbitMQConsumer()
