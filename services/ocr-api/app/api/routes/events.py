"""
SSE 事件流路由

提供 SSE 端点用于实时推送任务进度和统计信息
"""
import logging
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status

from app import crud
from app.api.deps import DBSession, CurrentUserInfo

from app.events import event_bus

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/dg/events", tags=["Events"])


def _ensure_division_access(
    requested_division_id: int | None,
    division_ids: list[int] | None,
) -> None:
    if requested_division_id is None or division_ids is None:
        return
    if requested_division_id not in division_ids:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问该区县数据",
        )


@router.get("/stream")
async def event_stream(
    session: DBSession,
    current_user: CurrentUserInfo,
    task_id: Annotated[int | None, Query(description="任务ID，None 表示接收所有事件")] = None,
    division_id: Annotated[int | None, Query(description="区县ID")] = None,
):
    """
    SSE 事件流端点

    客户端可以订阅特定任务的事件或全局事件

    - **task_id**: 如果指定，则只接收该任务的事件；如果为 None，则接收所有事件

    事件格式:
    - task_progress: 任务进度更新
        {
            "event": "task_progress",
            "task_id": 123,
            "progress": 50.0,
            "completed_count": 5,
            "failed_count": 1,
            "total_count": 10,
            "status": "PROCESSING",
            "timestamp": "2024-01-01T12:00:00"
        }
    - stats_update: 统计信息更新
        {
            "event": "stats_update",
            "queue_backlog": {"high": 0, "normal": 5, "low": 0},
            "today_processed": 100,
            "today_total": 120,
            "today_success_rate": 83.33,
            "timestamp": "2024-01-01T12:00:00"
        }
    """
    division_ids = current_user.get("division_ids")
    _ensure_division_access(division_id, division_ids)

    if task_id is not None:
        task = await crud.get_ocr_task(session, task_id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="任务不存在",
            )
        effective_divisions = [division_id] if division_id is not None else division_ids
        if (
            effective_divisions is not None
            and task.division_id is not None
            and task.division_id not in effective_divisions
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权访问该区县数据",
            )

    return await event_bus.get_event_stream(task_id)


@router.get("/health")
async def events_health():
    """事件服务健康检查"""
    return {"status": "healthy", "service": "events"}
