"""
API 路由汇总
"""
from fastapi import APIRouter

from app.api.routes import archive_router
from app.systems.data_governance.verification.routes import router as verification_router
from app.systems.data_governance.statistics.routes import router as statistics_router

api_router = APIRouter()

api_router.include_router(archive_router)
api_router.include_router(verification_router)
api_router.include_router(statistics_router)
