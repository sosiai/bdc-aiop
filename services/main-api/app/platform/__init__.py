# 平台层模块
from app.platform.auth import router as auth_router
from app.platform.menu import router as menu_router
from app.platform.rbac import router as rbac_router
from app.platform.user import router as user_router

__all__ = ["auth_router", "menu_router", "rbac_router", "user_router"]
