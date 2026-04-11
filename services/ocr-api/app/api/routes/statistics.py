"""
统计 API 路由
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.api.deps import DBSession, CurrentUserInfo
from app.schemas import (
    ArchiveTypeStatsResponse,
    StatisticsOverviewResponse,
    TaskTrendResponse,
)

router = APIRouter(prefix="/dg/statistics", tags=["Statistics"])


@router.get("/overview", response_model=StatisticsOverviewResponse)
async def get_overview(
    session: DBSession,
    user_info: CurrentUserInfo,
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
    stats = await crud.get_statistics_overview(session, division_ids)
    return StatisticsOverviewResponse(**stats)


@router.get("/trend", response_model=TaskTrendResponse)
async def get_trend(
    session: DBSession,
    user_info: CurrentUserInfo,
    days: int = 7,
) -> TaskTrendResponse:
    """
    获取任务趋势

    - **days**: 查询天数，默认7天
    """
    division_ids = user_info.get("division_ids")
    trend = await crud.get_task_trend(session, days, division_ids)
    return TaskTrendResponse(success=True, data=trend)


@router.get("/archive-types", response_model=ArchiveTypeStatsResponse)
async def get_archive_type_stats(
    session: DBSession,
    user_info: CurrentUserInfo,
) -> ArchiveTypeStatsResponse:
    """
    获取档案类型统计

    返回各档案类型的处理量统计和成功率
    """
    division_ids = user_info.get("division_ids")
    stats = await crud.get_archive_type_stats(session, division_ids)
    return ArchiveTypeStatsResponse(success=True, data=stats)
