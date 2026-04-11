# 菜单管理模块
from app.platform.menu.models import Menu
from app.platform.menu.routes import router as menu_router

__all__ = ["Menu", "menu_router"]
