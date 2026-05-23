"""
API 路由主文件
"""
from fastapi import APIRouter

from app.api.routes import (
    alert_rules,
    events,
    lookup_rules,
    prompt_templates,
    review_workbench,
    statistics,
    tasks,
    templates,
    validations,
)

api_router = APIRouter()

# 模板管理路由
api_router.include_router(templates.router)

# 任务管理路由
api_router.include_router(tasks.router)

# 验证路由
api_router.include_router(validations.router)

# 审阅工作台路由
api_router.include_router(review_workbench.router)

# 统计路由
api_router.include_router(statistics.router)

# 事件路由 (SSE)
api_router.include_router(events.router)

# 预警规则路由
api_router.include_router(alert_rules.router)

# 提示词模板路由
api_router.include_router(prompt_templates.router)

# 标准值回查规则路由
api_router.include_router(lookup_rules.router)
