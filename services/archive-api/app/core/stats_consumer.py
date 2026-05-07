"""
Archive-API 统计消息消费者模块

负责从 RabbitMQ 消费预处理完成消息，缓冲批量更新数据库
"""

import asyncio
import json
import logging
import threading
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

import aio_pika
from aio_pika import RobustConnection, RobustChannel, IncomingMessage

from app.core.config import settings

logger = logging.getLogger(__name__)


@dataclass
class PreprocessStatsMessage:
    """预处理统计消息"""
    batch_id: int
    archive_file_id: int
    success: bool
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class StatsBuffer:
    """
    统计消息缓冲区

    线程安全的缓冲区，按秒批量刷新到数据库
    """

    def __init__(self, flush_interval: float = 1.0):
        """
        初始化缓冲区

        Args:
            flush_interval: 刷新间隔（秒），默认 1 秒
        """
        self._buffer: dict[int, dict[str, int]] = defaultdict(lambda: {"success": 0, "failed": 0})
        self._lock = threading.Lock()
        self._flush_interval = flush_interval
        self._last_flush_time = datetime.now(timezone.utc)
        self._pending_messages: list[PreprocessStatsMessage] = []

    def add_message(self, message: PreprocessStatsMessage) -> None:
        """
        添加消息到缓冲区

        Args:
            message: 预处理统计消息
        """
        with self._lock:
            self._pending_messages.append(message)
            if message.success:
                self._buffer[message.batch_id]["success"] += 1
            else:
                self._buffer[message.batch_id]["failed"] += 1

    def should_flush(self) -> bool:
        """检查是否需要刷新"""
        elapsed = (datetime.now(timezone.utc) - self._last_flush_time).total_seconds()
        return elapsed >= self._flush_interval and self._pending_messages

    def get_and_clear(self) -> tuple[dict[int, dict[str, int]], list[PreprocessStatsMessage]]:
        """
        获取缓冲区数据并清空

        Returns:
            (batch_id -> {success, failed}, 待处理的原始消息列表)
        """
        with self._lock:
            data = dict(self._buffer)
            messages = list(self._pending_messages)
            self._buffer.clear()
            self._pending_messages.clear()
            self._last_flush_time = datetime.now(timezone.utc)
            return data, messages


class StatsDatabaseUpdater:
    """
    统计数据库更新器

    负责将缓冲的统计增量更新到数据库
    """

    def __init__(self, session_factory=None):
        """
        初始化更新器

        Args:
            session_factory: 数据库会话工厂，默认使用 archive-api 的 session
        """
        from app.core.database import SessionFactory
        self._session_factory = session_factory or SessionFactory

    def batch_update_stats(self, stats: dict[int, dict[str, int]]) -> bool:
        """
        批量更新统计到数据库

        Args:
            stats: {batch_id: {success: int, failed: int}, ...}

        Returns:
            是否更新成功
        """
        if not stats:
            return True

        try:
            from app.systems.data_governance.archive.models import ArchiveBatch

            session = self._session_factory()
            try:
                for batch_id, counts in stats.items():
                    batch = session.get(ArchiveBatch, batch_id)
                    if batch:
                        # 更新批次统计字段
                        # 注意：这里假设 ArchiveBatch 有相应的统计字段
                        # 如果没有，需要扩展模型
                        if hasattr(batch, "processed_count"):
                            batch.processed_count = batch.processed_count or 0
                            batch.processed_count += counts.get("success", 0) + counts.get("failed", 0)
                        if hasattr(batch, "success_count"):
                            batch.success_count = batch.success_count or 0
                            batch.success_count += counts.get("success", 0)
                        if hasattr(batch, "failed_count"):
                            batch.failed_count = batch.failed_count or 0
                            batch.failed_count += counts.get("failed", 0)
                        session.add(batch)

                session.commit()
                logger.info(f"批量更新统计成功: {len(stats)} 个批次")
                return True
            except Exception as e:
                session.rollback()
                logger.error(f"批量更新统计失败: {e}", exc_info=True)
                return False
            finally:
                session.close()
        except Exception as e:
            logger.error(f"数据库连接失败: {e}", exc_info=True)
            return False


class StatsConsumer:
    """
    统计消息消费者

    负责：
    1. 连接 RabbitMQ 消费预处理完成消息
    2. 缓冲消息，定时批量更新数据库
    """

    QUEUE_NAME = "archive.preprocess.stats"
    ROUTING_KEY = "archive.preprocess.stats"

    def __init__(
        self,
        flush_interval: float = 1.0,
        session_factory=None,
    ):
        """
        初始化消费者

        Args:
            flush_interval: 缓冲刷新间隔（秒）
            session_factory: 数据库会话工厂
        """
        self._connection: RobustConnection | None = None
        self._channel: RobustChannel | None = None
        self._buffer = StatsBuffer(flush_interval=flush_interval)
        self._updater = StatsDatabaseUpdater(session_factory=session_factory)
        self._running = False
        self._flush_task: asyncio.Task | None = None
        self._consumer_tag: Optional[str] = None

    async def connect(self) -> None:
        """建立 MQ 连接"""
        if self._connection is None or self._connection.is_closed:
            self._connection = await aio_pika.connect_robust(
                settings.RABBITMQ_URL,
                timeout=10,
            )
            self._channel = await self._connection.channel()
            # 设置 QoS，批量消费
            await self._channel.set_qos(prefetch_count=100)

    async def close(self) -> None:
        """关闭 MQ 连接"""
        self._running = False
        if self._flush_task:
            self._flush_task.cancel()
            try:
                await self._flush_task
            except asyncio.CancelledError:
                pass

        if self._consumer_tag and self._channel:
            await self._channel.basic_cancel(self._consumer_tag)

        if self._channel:
            await self._channel.close()
        if self._connection and not self._connection.is_closed:
            await self._connection.close()

    async def _process_message(self, message: IncomingMessage) -> None:
        """
        处理接收到的消息

        Args:
            message: 收到的 MQ 消息
        """
        try:
            body = json.loads(message.body.decode())
            stats_message = PreprocessStatsMessage(
                batch_id=body.get("batch_id", 0),
                archive_file_id=body.get("archive_file_id", 0),
                success=body.get("success", False),
                created_at=body.get("created_at", datetime.now(timezone.utc).isoformat()),
            )
            self._buffer.add_message(stats_message)
            await message.ack()
            logger.debug(f"收到统计消息: batch_id={stats_message.batch_id}, "
                        f"archive_file_id={stats_message.archive_file_id}, "
                        f"success={stats_message.success}")
        except Exception as e:
            logger.error(f"处理统计消息失败: {e}", exc_info=True)
            # 拒绝消息，不重新入队
            await message.reject(requeue=False)

    async def _flush_loop(self) -> None:
        """定时刷新缓冲区的循环"""
        while self._running:
            try:
                await asyncio.sleep(self._buffer._flush_interval)
                if self._buffer.should_flush():
                    stats, messages = self._buffer.get_and_clear()
                    if stats:
                        success = self._updater.batch_update_stats(stats)
                        if success:
                            logger.info(f"刷新统计缓冲区: {len(stats)} 批次, {len(messages)} 条消息")
                        else:
                            # 更新失败，将消息重新放回缓冲区
                            for msg in messages:
                                self._buffer.add_message(msg)
                            logger.warning("统计更新失败，消息已重新缓冲")
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"刷新缓冲区失败: {e}", exc_info=True)

    async def start_consuming(self) -> None:
        """开始消费消息"""
        await self.connect()

        # 声明队列
        queue = await self._channel.declare_queue(
            self.QUEUE_NAME,
            durable=True,
        )

        # 开始消费
        self._running = True
        self._flush_task = asyncio.create_task(self._flush_loop())

        self._consumer_tag = await queue.consume(
            self._process_message,
        )

        logger.info(f"开始消费统计消息，队列: {self.QUEUE_NAME}")

    async def publish_stats(
        self,
        batch_id: int,
        archive_file_id: int,
        success: bool,
    ) -> bool:
        """
        发布预处理统计消息

        Args:
            batch_id: 批次ID
            archive_file_id: 档案文件ID
            success: 是否成功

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

        message = aio_pika.Message(
            body=json.dumps(message_body, ensure_ascii=False).encode(),
            content_type="application/json",
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )

        try:
            await self._channel.default_exchange.publish(
                message,
                routing_key=self.ROUTING_KEY,
            )
            logger.debug(f"发布统计消息: batch_id={batch_id}, archive_file_id={archive_file_id}, success={success}")
            return True
        except Exception as e:
            logger.error(f"发布统计消息失败: {e}", exc_info=True)
            return False


# 全局统计消费者实例（单例）
_stats_consumer: StatsConsumer | None = None


def get_stats_consumer() -> StatsConsumer:
    """获取全局统计消费者实例"""
    global _stats_consumer
    if _stats_consumer is None:
        _stats_consumer = StatsConsumer()
    return _stats_consumer


async def start_stats_consumer() -> None:
    """启动全局统计消费者"""
    consumer = get_stats_consumer()
    await consumer.start_consuming()


async def stop_stats_consumer() -> None:
    """停止全局统计消费者"""
    global _stats_consumer
    if _stats_consumer:
        await _stats_consumer.close()
        _stats_consumer = None
