"""
统计 API 路由
"""
from fastapi import APIRouter, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.api.deps import DBSession, CurrentUserInfo
from app.schemas import (
    ArchiveTypeStatsResponse,
    BatchOcrStatsResponse,
    StatisticsOverviewResponse,
    TaskTrendResponse,
)

router = APIRouter(prefix="/dg/statistics", tags=["Statistics"])


def _ensure_division_access(
    requested_division_id: int | None,
    division_ids: list[int] | None,
) -> None:
    if requested_division_id is None or division_ids is None:
        return
    if requested_division_id not in division_ids:
        raise HTTPException(status_code=403, detail="无权访问该区县数据")


@router.get("/overview", response_model=StatisticsOverviewResponse)
async def get_overview(
    session: DBSession,
    user_info: CurrentUserInfo,
    division_id: int | None = None,
) -> StatisticsOverviewResponse:
    """
    获取统计概览

    返回核心指标：
    - 今日处理量
    - 今日识别成功率
    - 平均处理时间
    - 任务状态统计
    - 队列积压情况
    """
    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)
    stats = await crud.get_statistics_overview(
        session, [division_id] if division_id is not None else division_ids
    )
    return StatisticsOverviewResponse(**stats)


@router.get("/trend", response_model=TaskTrendResponse)
async def get_trend(
    session: DBSession,
    user_info: CurrentUserInfo,
    days: int = 7,
    division_id: int | None = None,
) -> TaskTrendResponse:
    """
    获取任务趋势

    - **days**: 查询天数，默认7天
    """
    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)
    trend = await crud.get_task_trend(
        session, days, [division_id] if division_id is not None else division_ids
    )
    return TaskTrendResponse(success=True, data=trend)


@router.get("/batches", response_model=BatchOcrStatsResponse)
async def get_batch_ocr_stats(
    session: DBSession,
    user_info: CurrentUserInfo,
    division_id: int | None = None,
) -> BatchOcrStatsResponse:
    """
    获取各批次的 OCR 阶段统计

    返回每个批次的任务数/完成数/子任务数/结果数，供批次进度看板使用。
    """
    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)
    stats = await crud.get_batch_ocr_stats(
        session, [division_id] if division_id is not None else division_ids
    )
    return BatchOcrStatsResponse(data=stats)


@router.get("/archive-types", response_model=ArchiveTypeStatsResponse)
async def get_archive_type_stats(
    session: DBSession,
    user_info: CurrentUserInfo,
    division_id: int | None = None,
) -> ArchiveTypeStatsResponse:
    """
    获取档案类型统计

    返回各档案类型的处理量统计和成功率
    """
    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)
    stats = await crud.get_archive_type_stats(
        session, [division_id] if division_id is not None else division_ids
    )
    return ArchiveTypeStatsResponse(success=True, data=stats)
