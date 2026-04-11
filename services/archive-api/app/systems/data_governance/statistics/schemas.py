"""
Statistics 统计 Pydantic Schemas
"""
from typing import Optional, List
from pydantic import BaseModel, Field


class QueueBacklogItem(BaseModel):
    """队列积压项"""
    high: int = 0
    normal: int = 0
    low: int = 0


class StatisticsOverview(BaseModel):
    """统计概览"""
    today_processed: int = 0
    today_total: int = 0
    today_success_rate: float = 0.0
    avg_processing_time_ms: float = 0.0
    pending_tasks: int = 0
    processing_tasks: int = 0
    completed_tasks: int = 0
    failed_tasks: int = 0
    queue_backlog: QueueBacklogItem = Field(default_factory=QueueBacklogItem)


class TaskTrendItem(BaseModel):
    """任务趋势项"""
    date: str
    created_count: int = 0
    completed_count: int = 0
    success_count: int = 0
    failed_count: int = 0
    success_rate: float = 0.0


class ArchiveTypeStatsItem(BaseModel):
    """档案类型统计项"""
    archive_type: str
    total_count: int = 0
    success_count: int = 0
    failed_count: int = 0
    success_rate: float = 0.0
