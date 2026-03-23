# 平台层模块
from app.platform.auth import router as auth_router
from app.platform.rbac import router as rbac_router

__all__ = ["auth_router", "rbac_router"]
