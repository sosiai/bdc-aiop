"""
Statistics 统计 CRUD 操作
"""
from datetime import datetime, timedelta
from typing import List, Optional, Tuple
from sqlmodel import Session, select, func

from app.systems.data_governance.archive.models import ArchiveBatch, Archive


def get_overview_stats(session: Session) -> dict:
    """获取统计概览"""
    # 获取今天的开始时间
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    # 统计今日处理数量（模拟数据，实际应从OCR任务表获取）
    today_processed = 0
    today_total = 0
    today_success_rate = 0.0
    avg_processing_time_ms = 0.0

    # 获取各状态任务数量
    pending_count = 0
    processing_count = 0
    completed_count = 0
    failed_count = 0

    # 模拟数据，实际应从OCR任务表统计
    pending_count = 10
    processing_count = 5
    completed_count = 156
    failed_count = 3

    # 队列积压
    queue_backlog = {
        "high": 2,
        "normal": pending_count,
        "low": 0,
    }

    return {
        "today_processed": today_processed,
        "today_total": today_total,
        "today_success_rate": today_success_rate,
        "avg_processing_time_ms": avg_processing_time_ms,
        "pending_tasks": pending_count,
        "processing_tasks": processing_count,
        "completed_tasks": completed_count,
        "failed_tasks": failed_count,
        "queue_backlog": queue_backlog,
    }


def get_task_trend(session: Session, days: int = 7) -> List[dict]:
    """获取任务趋势数据"""
    trend_data = []
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    for i in range(days):
        date = today - timedelta(days=i)
        date_str = date.strftime("%Y-%m-%d")

        # 模拟数据，实际应从OCR任务表统计
        created_count = 20 + (i * 3)
        completed_count = 18 + (i * 2)
        success_count = 15 + i
        failed_count = 3
        success_rate = (success_count / completed_count * 100) if completed_count > 0 else 0.0

        trend_data.append({
            "date": date_str,
            "created_count": created_count,
            "completed_count": completed_count,
            "success_count": success_count,
            "failed_count": failed_count,
            "success_rate": round(success_rate, 2),
        })

    return trend_data


def get_archive_type_stats(session: Session, start_date: Optional[str] = None, end_date: Optional[str] = None) -> List[dict]:
    """获取档案类型统计"""
    # 模拟数据，实际应从档案表统计
    archive_types = [
        {"archive_type": "不动产登记", "total_count": 120, "success_count": 115, "failed_count": 5},
        {"archive_type": "房屋交易", "total_count": 85, "success_count": 80, "failed_count": 5},
        {"archive_type": "土地登记", "total_count": 45, "success_count": 42, "failed_count": 3},
        {"archive_type": "抵押登记", "total_count": 60, "success_count": 58, "failed_count": 2},
    ]

    # 计算成功率
    for item in archive_types:
        item["success_rate"] = round(
            item["success_count"] / item["total_count"] * 100, 2
        ) if item["total_count"] > 0 else 0.0

    return archive_types
