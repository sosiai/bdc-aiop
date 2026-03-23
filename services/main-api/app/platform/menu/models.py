"""
菜单模块 - 数据模型

支持前端动态菜单的层级结构
"""

from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Field, SQLModel


def get_datetime_utc() -> datetime:
    """获取当前 UTC 时间"""
    return datetime.now(timezone.utc)


class MenuType(str):
    """菜单类型"""
    DIRECTORY = "directory"  # 目录
    MENU = "menu"  # 菜单
    BUTTON = "button"  # 按钮


class MenuBase(SQLModel):
    """菜单基础属性"""
    name: str = Field(max_length=50, description="菜单名称")
    code: str = Field(max_length=50, description="菜单编码（唯一标识）")
    path: Optional[str] = Field(default=None, max_length=255, description="路由路径")
    component: Optional[str] = Field(default=None, max_length=255, description="前端组件路径")
    icon: Optional[str] = Field(default=None, max_length=50, description="图标")
    order_num: int = Field(default=0, description="排序号")
    menu_type: str = Field(default=MenuType.MENU, description="菜单类型: directory/menu/button")
    is_visible: bool = Field(default=True, description="是否显示")
    is_cache: bool = Field(default=False, description="是否缓存")
    is_affix: bool = Field(default=False, description="是否固定")
    description: Optional[str] = Field(default=None, description="描述")


class MenuCreate(MenuBase):
    """菜单创建 Schema"""
    parent_id: Optional[int] = Field(default=None, description="父菜单ID")


class MenuUpdate(SQLModel):
    """菜单更新 Schema"""
    name: Optional[str] = Field(default=None, max_length=50)
    code: Optional[str] = Field(default=None, max_length=50)
    path: Optional[str] = Field(default=None, max_length=255)
    component: Optional[str] = Field(default=None, max_length=255)
    icon: Optional[str] = Field(default=None, max_length=50)
    order_num: Optional[int] = None
    menu_type: Optional[str] = None
    parent_id: Optional[int] = None
    is_visible: Optional[bool] = None
    is_cache: Optional[bool] = None
    is_affix: Optional[bool] = None
    description: Optional[str] = None


class Menu(MenuBase, table=True):
    """
    菜单表 (bdc_menu)

    索引: PRIMARY KEY (id), UNIQUE (code), INDEX (parent_id), INDEX (order_num)
    """
    __tablename__ = "bdc_menu"

    id: Optional[int] = Field(default=None, primary_key=True)
    parent_id: Optional[int] = Field(default=None, description="父菜单ID")
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="更新时间"
    )


class MenuPublic(MenuBase):
    """菜单公开信息"""
    id: int
    parent_id: Optional[int] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


# ============================================================================
# 角色-菜单关联表
# ============================================================================

class RoleMenuBase(SQLModel):
    """角色菜单关联基础属性"""
    role_id: int = Field(description="角色ID")
    menu_id: int = Field(description="菜单ID")


class RoleMenuCreate(RoleMenuBase):
    """角色菜单关联创建 Schema"""
    pass


class RoleMenu(RoleMenuBase, table=True):
    """
    角色-菜单关联表 (bdc_role_menu)

    索引: PRIMARY KEY (id), UNIQUE (role_id, menu_id), INDEX (role_id)
    """
    __tablename__ = "bdc_role_menu"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
