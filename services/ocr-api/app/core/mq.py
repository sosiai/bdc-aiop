import json
import uuid
from datetime import datetime, timezone
from typing import Any

import aio_pika
from aio_pika import ExchangeType, Message
from aio_pika.abc import AbstractChannel, AbstractConnection, AbstractExchange

from app.core.config import settings


class MQProducer:
    """RabbitMQ 消息生产者"""

    def __init__(self):
        self._connection: AbstractConnection | None = None
        self._channel: AbstractChannel | None = None
        self._exchange: AbstractExchange | None = None

    async def connect(self) -> None:
        """建立 RabbitMQ 连接"""
        if self._connection is None or self._connection.is_closed:
            self._connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
            self._channel = await self._connection.channel()

            # 声明广播交换机
            self._exchange = await self._channel.declare_exchange(
                "bdc_ocr",
                ExchangeType.DIRECT,
                durable=True,
            )

    async def disconnect(self) -> None:
        """关闭 RabbitMQ 连接"""
        if self._connection and not self._connection.is_closed:
            await self._connection.close()
            self._connection = None
            self._channel = None
            self._exchange = None

    async def publish_task(
        self,
        queue_name: str,
        payload: dict[str, Any],
        priority: str = "NORMAL",
    ) -> str:
        """
        发布 OCR 任务消息到指定队列

        Args:
            queue_name: 队列名称
            payload: 消息体
            priority: 优先级 HIGH/NORMAL/LOW

        Returns:
            message_id: 消息唯一ID
        """
        await self.connect()

        message_id = str(uuid.uuid4())
        timestamp = datetime.now(timezone.utc).isoformat()

        # 构建消息头
        headers = {
            "priority": priority,
            "retry_count": 0,
            "max_retries": 3,
        }

        # 构建完整消息
        message_body = {
            "message_id": message_id,
            "message_type": "TASK",
            "timestamp": timestamp,
            "payload": payload,
        }

        # 声明队列
        queue = await self._channel.declare_queue(
            queue_name,
            durable=True,
            arguments={
                "x-dead-letter-exchange": "",
                "x-dead-letter-routing-key": settings.OCR_QUEUE_DLQ,
                "x-message-ttl": 86400000,  # 24小时
            },
        )

        # 绑定队列到交换机
        await queue.bind(self._exchange, routing_key=queue_name)

        # 发布消息
        await self._exchange.publish(
            Message(
                body=json.dumps(message_body, ensure_ascii=False).encode(),
                content_type="application/json",
                headers=headers,
                message_id=message_id,
            ),
            routing_key=queue_name,
        )

        return message_id

    async def publish_result(
        self,
        subtask_id: str,
        status: str,
        ocr_result_json: dict[str, Any] | None = None,
        processing_time_ms: int | None = None,
        error_message: str | None = None,
    ) -> str:
        """
        发布 OCR 结果消息

        Args:
            subtask_id: 子任务ID
            status: 处理状态 SUCCESS/FAILED
            ocr_result_json: OCR 结果 JSON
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
            "status": status,
            "ocr_result_json": ocr_result_json,
            "processing_time_ms": processing_time_ms,
            "error_message": error_message,
        }

        message_body = {
            "message_id": message_id,
            "message_type": "RESULT",
            "timestamp": timestamp,
            "payload": payload,
        }

        # 直接发布到结果队列
        await self._channel.default_exchange.publish(
            Message(
                body=json.dumps(message_body, ensure_ascii=False).encode(),
                content_type="application/json",
                message_id=message_id,
            ),
            routing_key=settings.OCR_QUEUE_RESULT,
        )

        return message_id


# 全局 MQ 生产者实例
mq_producer = MQProducer()
