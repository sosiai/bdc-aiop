from fastapi import APIRouter

from app.api.routes import items, login, private, users, utils
from app.core.config import settings
from app.platform.auth import router as auth_router
from app.platform.menu import router as menu_router
from app.platform.rbac import router as rbac_router
from app.platform.user import router as user_router

api_router = APIRouter()
api_router.include_router(login.router)
api_router.include_router(users.router)
api_router.include_router(utils.router)
api_router.include_router(items.router)
api_router.include_router(auth_router)  # 平台层认证模块
api_router.include_router(rbac_router)  # 平台层RBAC模块
api_router.include_router(user_router)  # 平台层用户管理模块
api_router.include_router(menu_router)  # 平台层菜单管理模块


if settings.ENVIRONMENT == "local":
    api_router.include_router(private.router)
