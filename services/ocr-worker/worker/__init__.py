"""
OCR Worker 主入口
"""
import asyncio
import logging
import signal
import sys
from typing import Optional

from worker.core.config import settings
from worker.core.db import db
from worker.consumer import consumer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class Worker:
    """OCR Worker"""

    def __init__(self):
        self._running = False

    async def start(self) -> None:
        """启动 Worker"""
        logger.info("=" * 50)
        logger.info("OCR Worker 启动中...")
        logger.info("=" * 50)

        logger.info("连接数据库...")
        await db.connect()
        logger.info("数据库连接成功")

        logger.info("连接 RabbitMQ...")
        await consumer.connect()
        await consumer.start_consuming()

        self._running = True
        logger.info("=" * 50)
        logger.info("OCR Worker 运行中，等待任务...")
        logger.info(f"消费队列: {settings.OCR_QUEUE_HIGH}, {settings.OCR_QUEUE_NORMAL}, {settings.OCR_QUEUE_LOW}")
        logger.info("=" * 50)

        while self._running:
            await asyncio.sleep(1)

    async def stop(self) -> None:
        """停止 Worker"""
        logger.info("收到停止信号，正在关闭...")
        self._running = False
        await consumer.disconnect()
        await db.disconnect()
        logger.info("OCR Worker 已停止")


_worker: Optional[Worker] = None


async def main() -> None:
    """主函数"""
    global _worker
    _worker = Worker()

    loop = asyncio.get_event_loop()

    def signal_handler():
        if _worker:
            asyncio.create_task(_worker.stop())

    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, signal_handler)

    try:
        await _worker.start()
    except Exception as e:
        logger.error(f"Worker 异常退出: {e}")
        if _worker:
            await _worker.stop()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
