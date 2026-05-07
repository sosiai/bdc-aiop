"""
事件广播服务

全局 EventBus 单例，按 task_id 订阅 SSE 客户端
"""
import asyncio
import logging
from collections import defaultdict
from typing import Any

from sse_starlette.sse import EventSourceResponse

from app.events.types import EventType, StatsEvent, TaskProgressEvent

logger = logging.getLogger(__name__)


class EventBus:
    """全局事件总线"""

    _instance: "EventBus | None" = None

    def __new__(cls) -> "EventBus":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init()
        return cls._instance

    def _init(self) -> None:
        """初始化内部状态"""
        self._subscribers: dict[int, list[asyncio.Queue]] = defaultdict(list)
        self._global_subscribers: list[asyncio.Queue] = []  # 全局订阅者（接收所有事件）
        self._lock = asyncio.Lock()

    async def subscribe(self, task_id: int | None = None) -> asyncio.Queue:
        """
        订阅事件

        Args:
            task_id: 如果为 None，则订阅全局事件；否则只订阅该任务的事件

        Returns:
            事件队列
        """
        queue: asyncio.Queue = asyncio.Queue(maxsize=100)
        async with self._lock:
            if task_id is None:
                self._global_subscribers.append(queue)
                logger.info(f"新的全局订阅者, 当前全局订阅数: {len(self._global_subscribers)}")
            else:
                self._subscribers[task_id].append(queue)
                logger.info(f"新的任务订阅: task_id={task_id}, 当前订阅数: {len(self._subscribers[task_id])}")
        return queue

    async def unsubscribe(self, task_id: int | None, queue: asyncio.Queue) -> None:
        """
        取消订阅

        Args:
            task_id: 任务 ID，None 表示全局订阅
            queue: 要移除的队列
        """
        async with self._lock:
            if task_id is None:
                if queue in self._global_subscribers:
                    self._global_subscribers.remove(queue)
                    logger.info(f"全局订阅者取消订阅, 剩余: {len(self._global_subscribers)}")
            else:
                if queue in self._subscribers[task_id]:
                    self._subscribers[task_id].remove(queue)
                    logger.info(f"任务订阅取消: task_id={task_id}, 剩余: {len(self._subscribers[task_id])}")

    async def publish_task_progress(self, event: TaskProgressEvent) -> None:
        """
        发布任务进度事件

        Args:
            event: 任务进度事件
        """
        data = event.to_dict()
        async with self._lock:
            # 发送给指定任务的订阅者
            task_queues = self._subscribers.get(event.task_id, [])
            # 发送给全局订阅者
            all_queues = list(task_queues) + self._global_subscribers

        if not all_queues:
            return

        # 向所有订阅者发送事件
        futures = []
        for queue in all_queues:
            try:
                # 非阻塞放入队列，超时则跳过
                await asyncio.wait_for(queue.put(data), timeout=0.1)
            except asyncio.TimeoutError:
                logger.warning(f"队列已满，跳过事件: task_id={event.task_id}")
            except Exception as e:
                logger.error(f"发送事件失败: {e}")

        if all_queues:
            logger.debug(f"任务进度事件已发布: task_id={event.task_id}, 订阅者数: {len(all_queues)}")

    async def publish_stats(self, event: StatsEvent) -> None:
        """
        发布统计事件（全局广播）

        Args:
            event: 统计事件
        """
        data = event.to_dict()
        async with self._lock:
            all_queues = list(self._global_subscribers)

        if not all_queues:
            return

        for queue in all_queues:
            try:
                await asyncio.wait_for(queue.put(data), timeout=0.1)
            except asyncio.TimeoutError:
                logger.warning("统计队列已满，跳过事件")
            except Exception as e:
                logger.error(f"发送统计事件失败: {e}")

        if all_queues:
            logger.debug(f"统计事件已发布, 订阅者数: {len(all_queues)}")

    async def get_event_stream(self, task_id: int | None = None):
        """
        获取 SSE 事件流

        Args:
            task_id: 如果为 None，则接收所有事件；否则只接收该任务的事件

        Returns:
            SSE EventSourceResponse
        """
        queue = await self.subscribe(task_id)

        async def event_generator():
            try:
                while True:
                    data = await queue.get()
                    yield {"event": data.get("event", "message"), "data": data}
            except asyncio.CancelledError:
                logger.info(f"SSE 连接取消: task_id={task_id}")
            finally:
                await self.unsubscribe(task_id, queue)

        return EventSourceResponse(event_generator())


# 全局单例
event_bus = EventBus()