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

    async def get_queue_message_count(self, queue_name: str) -> int:
        """
        获取队列中的消息数量（不消费，只是查看）

        Args:
            queue_name: 队列名称

        Returns:
            消息数量
        """
        await self.connect()
        queue = await self._channel.declare_queue(
            queue_name,
            durable=True,
            arguments={
                "x-dead-letter-exchange": "",
                "x-dead-letter-routing-key": settings.OCR_QUEUE_DLQ,
                "x-message-ttl": 86400000,
            },
        )
        # queue.declaration_result.message_count 才是真正的消息数
        return queue.declaration_result.message_count

    async def purge_queue(self, queue_name: str) -> int:
        """
        清空队列中的所有消息（不可逆）

        Args:
            queue_name: 队列名称

        Returns:
            被清除的消息数量
        """
        await self.connect()
        queue = await self._channel.declare_queue(
            queue_name,
            durable=True,
            arguments={
                "x-dead-letter-exchange": "",
                "x-dead-letter-routing-key": settings.OCR_QUEUE_DLQ,
                "x-message-ttl": 86400000,
            },
        )
        # purge() 会删除队列中所有消息并返回被删除的数量
        purged = await queue.purge()
        return purged

    async def find_and_remove_messages(
        self,
        queue_name: str,
        message_ids: list[str],
    ) -> list[str]:
        """
        在指定队列中查找并移除指定 message_id 的消息

        Args:
            queue_name: 队列名称
            message_ids: 要移除的 message_id 列表

        Returns:
            实际被移除的 message_id 列表
        """
        await self.connect()
        removed: list[str] = []
        queue = await self._channel.declare_queue(
            queue_name,
            durable=True,
            arguments={
                "x-dead-letter-exchange": "",
                "x-dead-letter-routing-key": settings.OCR_QUEUE_DLQ,
                "x-message-ttl": 86400000,
            },
        )

        # 使用 basic.get 遍历队列消息，不自动 ack，找到目标消息后 reject
        while True:
            # requeue=True 表示找不到就重新入队，False 表示真的消费掉
            msg = await self._channel.default_exchange.fetch(
                queue_name, timeout=1.0, requeue=False
            )
            if msg is None:
                break
            try:
                body = json.loads(msg.body.decode())
                msg_id = body.get("message_id", "")
                if msg_id in message_ids:
                    await msg.reject(requeue=False)
                    removed.append(msg_id)
                    if len(removed) == len(message_ids):
                        break
                else:
                    # 不是目标消息，重新入队（publish 回队列）
                    await self._exchange.publish(
                        Message(
                            body=msg.body,
                            content_type=msg.content_type,
                            headers=dict(msg.headers) if msg.headers else {},
                            message_id=msg.message_id or "",
                        ),
                        routing_key=queue_name,
                    )
            except Exception:
                # 解析失败的消息也重新入队
                await self._exchange.publish(
                    Message(
                        body=msg.body,
                        content_type=msg.content_type,
                        headers=dict(msg.headers) if msg.headers else {},
                        message_id=msg.message_id or "",
                    ),
                    routing_key=queue_name,
                )

        return removed

    async def republish_messages(
        self,
        queue_name: str,
        message_ids: list[str],
        new_message_ids: list[str],
    ) -> int:
        """
        在指定队列中查找指定消息并重新发布（用于 resume，复用原消息体但换新 ID）

        Args:
            queue_name: 队列名称
            message_ids: 原 message_id 列表（用于匹配）
            new_message_ids: 对应的新 message_id 列表

        Returns:
            重新发布的消息数量
        """
        await self.connect()
        republished = 0
        id_map = dict(zip(message_ids, new_message_ids))

        while True:
            msg = await self._channel.default_exchange.fetch(
                queue_name, timeout=1.0, requeue=False
            )
            if msg is None:
                break
            try:
                body = json.loads(msg.body.decode())
                old_id = body.get("message_id", "")
                if old_id in id_map:
                    # 用新 ID 重新发布，同时替换 payload 中的 message_id
                    body["message_id"] = id_map[old_id]
                    if "payload" in body and isinstance(body["payload"], dict):
                        # 子任务 subtask_id 也需要更新到新值（payload.task_id/payload.subtask_id 保持不变，
                        # 因为这些是业务ID，不影响重新发布）
                        pass
                    await self._exchange.publish(
                        Message(
                            body=json.dumps(body, ensure_ascii=False).encode(),
                            content_type="application/json",
                            headers=dict(msg.headers) if msg.headers else {},
                            message_id=id_map[old_id],
                        ),
                        routing_key=queue_name,
                    )
                    await msg.reject(requeue=False)
                    republished += 1
                    if republished == len(id_map):
                        break
                else:
                    # 非目标消息重新入队
                    await self._exchange.publish(
                        Message(
                            body=msg.body,
                            content_type=msg.content_type,
                            headers=dict(msg.headers) if msg.headers else {},
                            message_id=msg.message_id or "",
                        ),
                        routing_key=queue_name,
                    )
            except Exception:
                await self._exchange.publish(
                    Message(
                        body=msg.body,
                        content_type=msg.content_type,
                        headers=dict(msg.headers) if msg.headers else {},
                        message_id=msg.message_id or "",
                    ),
                    routing_key=queue_name,
                )

        return republished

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
