"""
SSE 事件类型定义
"""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class EventType(str, Enum):
    """事件类型枚举"""

    TASK_PROGRESS = "task_progress"  # 任务进度更新
    STATS_UPDATE = "stats_update"  # 统计信息更新
    SYSTEM_STATUS = "system_status"  # 系统状态通知


class QueueBacklogLevel(str, Enum):
    """队列积压级别"""

    HIGH = "high"  # 高积压
    NORMAL = "normal"  # 正常
    LOW = "low"  # 空闲


@dataclass
class TaskProgressEvent:
    """任务进度事件"""

    task_id: int
    progress: float  # 0.0 - 100.0
    completed_count: int
    failed_count: int
    total_count: int
    status: str  # PENDING, PROCESSING, COMPLETED, FAILED
    event_type: EventType = EventType.TASK_PROGRESS
    timestamp: datetime = field(default_factory=lambda: datetime.utcnow())

    def to_dict(self) -> dict[str, Any]:
        return {
            "event": self.event_type.value,
            "event_type": self.event_type.value,
            "task_id": self.task_id,
            "progress": self.progress,
            "completed_count": self.completed_count,
            "failed_count": self.failed_count,
            "total_count": self.total_count,
            "status": self.status,
            "timestamp": self.timestamp.isoformat(),
        }


@dataclass
class StatsEvent:
    """统计事件"""

    queue_backlog: dict[str, int] | QueueBacklogLevel
    today_processed: int
    today_total: int
    today_success_rate: float
    event_type: EventType = EventType.STATS_UPDATE
    timestamp: datetime = field(default_factory=lambda: datetime.utcnow())

    def to_dict(self) -> dict[str, Any]:
        queue_backlog = (
            self.queue_backlog.value
            if isinstance(self.queue_backlog, QueueBacklogLevel)
            else self.queue_backlog
        )
        return {
            "event": self.event_type.value,
            "event_type": self.event_type.value,
            "queue_backlog": queue_backlog,
            "today_processed": self.today_processed,
            "today_total": self.today_total,
            "today_success_rate": self.today_success_rate,
            "timestamp": self.timestamp.isoformat(),
        }
