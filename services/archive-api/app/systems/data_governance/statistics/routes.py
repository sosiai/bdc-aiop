"""
Statistics 统计 API 路由
"""
from typing import Optional
from fastapi import APIRouter, Depends

from app.core.deps import SessionDep
from . import crud, schemas

router = APIRouter(prefix="/dg/statistics", tags=["Statistics"])


@router.get("/overview")
async def get_overview(session: SessionDep = Depends):
    """获取统计概览"""
    stats = crud.get_overview_stats(session=session)
    return {
        "success": True,
        "data": stats,
    }


@router.get("/trend")
async def get_trend(
    days: int = 7,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    session: SessionDep = Depends,
):
    """获取任务趋势"""
    trend_data = crud.get_task_trend(session=session, days=days)
    return {
        "success": True,
        "data": trend_data,
    }


@router.get("/archive-types")
async def get_archive_type_stats(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    session: SessionDep = Depends,
):
    """获取档案类型统计"""
    stats = crud.get_archive_type_stats(
        session=session,
        start_date=start_date,
        end_date=end_date,
    )
    return {
        "success": True,
        "data": stats,
    }
