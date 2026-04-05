"""
API 路由主文件
"""
from fastapi import APIRouter

from app.api.routes import statistics, templates, tasks, validations

api_router = APIRouter()

# 模板管理路由
api_router.include_router(templates.router)

# 任务管理路由
api_router.include_router(tasks.router)

# 验证路由
api_router.include_router(validations.router)

# 统计路由
api_router.include_router(statistics.router)
