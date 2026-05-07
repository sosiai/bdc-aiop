"""
Archive-API MQ 生产者模块

负责向 RabbitMQ 发送 OCR 任务消息
"""

import json
from datetime import datetime, timezone
from typing import Any

import aio_pika
from aio_pika import Message, RobustConnection

from app.core.config import settings


class MQProducer:
    """MQ 生产者"""

    def __init__(self):
        self._connection: RobustConnection | None = None
        self._channel: aio_pika.RobustChannel | None = None

    async def connect(self) -> None:
        """建立 MQ 连接"""
        if self._connection is None or self._connection.is_closed:
            self._connection = await aio_pika.connect_robust(
                settings.RABBITMQ_URL,
                timeout=10,
            )
            self._channel = await self._connection.channel()

    async def close(self) -> None:
        """关闭 MQ 连接"""
        if self._channel:
            await self._channel.close()
        if self._connection and not self._connection.is_closed:
            await self._connection.close()

    async def publish_archive_task(
        self,
        archive_id: int,
        business_id: str,
        division_id: int,
        archive_type: str,
        file_uuids: list[str],
        priority: int = 1,
    ) -> bool:
        """
        发布档案 OCR 任务到消息队列

        Args:
            archive_id: 档案ID
            business_id: 业务号
            division_id: 区县ID
            archive_type: 档案类型
            file_uuids: 文件UUID列表
            priority: 优先级 (1=high, 2=normal, 3=low)

        Returns:
            是否发布成功
        """
        await self.connect()

        # 确定队列名
        queue_map = {1: "ocr.priority.high", 2: "ocr.priority.normal", 3: "ocr.priority.low"}
        queue_name = queue_map.get(priority, "ocr.priority.normal")

        # 构造消息体
        message_body = {
            "archive_id": archive_id,
            "business_id": business_id,
            "division_id": division_id,
            "archive_type": archive_type,
            "file_uuids": file_uuids,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

        # 发布消息
        message = Message(
            body=json.dumps(message_body, ensure_ascii=False).encode(),
            content_type="application/json",
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )

        try:
            await self._channel.default_exchange.publish(
                message,
                routing_key=queue_name,
            )
            return True
        except Exception:
            return False

    async def publish_batch_task(
        self,
        batch_id: int,
        division_id: int,
        archive_type: str,
        source_type: str,
        archive_ids: list[int],
        priority: int = 2,
    ) -> bool:
        """
        发布批量 OCR 任务到消息队列

        Args:
            batch_id: 批次ID
            division_id: 区县ID
            archive_type: 档案类型
            source_type: 数据来源
            archive_ids: 档案ID列表
            priority: 优先级

        Returns:
            是否发布成功
        """
        await self.connect()

        queue_name = "ocr.priority.normal"
        queue_map = {1: "ocr.priority.high", 2: "ocr.priority.normal", 3: "ocr.priority.low"}
        queue_name = queue_map.get(priority, "ocr.priority.normal")

        message_body = {
            "batch_id": batch_id,
            "division_id": division_id,
            "archive_type": archive_type,
            "source_type": source_type,
            "archive_ids": archive_ids,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

        message = Message(
            body=json.dumps(message_body, ensure_ascii=False).encode(),
            content_type="application/json",
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )

        try:
            await self._channel.default_exchange.publish(
                message,
                routing_key=queue_name,
            )
            return True
        except Exception:
            return False

    async def publish_preprocess_stats(
        self,
        batch_id: int,
        archive_file_id: int,
        success: bool,
    ) -> bool:
        """
        发布预处理完成统计消息

        Args:
            batch_id: 批次ID
            archive_file_id: 档案文件ID
            success: 预处理是否成功

        Returns:
            是否发布成功
        """
        await self.connect()

        message_body = {
            "batch_id": batch_id,
            "archive_file_id": archive_file_id,
            "success": success,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

        message = Message(
            body=json.dumps(message_body, ensure_ascii=False).encode(),
            content_type="application/json",
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )

        try:
            await self._channel.default_exchange.publish(
                message,
                routing_key="archive.preprocess.stats",
            )
            return True
        except Exception:
            return False


# 全局 MQ 生产者实例
mq_producer = MQProducer()
