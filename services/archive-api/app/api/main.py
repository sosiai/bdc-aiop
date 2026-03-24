"""
API 路由汇总
"""
from fastapi import APIRouter

from app.api.routes import archive_router

api_router = APIRouter()

api_router.include_router(archive_router)
