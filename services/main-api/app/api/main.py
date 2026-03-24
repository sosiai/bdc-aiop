from fastapi import APIRouter

from app.api.routes import items, login, private, users, utils
from app.core.config import settings
from app.platform.auth import auth_router
from app.platform.menu import menu_router
from app.platform.rbac import rbac_router
from app.platform.system import system_router
from app.platform.user import user_router

api_router = APIRouter()
api_router.include_router(login.router)
api_router.include_router(users.router)
api_router.include_router(utils.router)
api_router.include_router(items.router)
api_router.include_router(auth_router)  # 平台层认证模块
api_router.include_router(rbac_router)  # 平台层RBAC模块
api_router.include_router(user_router)  # 平台层用户管理模块
api_router.include_router(menu_router)  # 平台层菜单管理模块
api_router.include_router(system_router)  # 平台层系统配置模块（业务字段/档案类型/OCR模型）


if settings.ENVIRONMENT == "local":
    api_router.include_router(private.router)
