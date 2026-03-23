"""
菜单模块 - Pydantic Schema

定义菜单管理相关的 API 请求/响应数据结构
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class MenuResponse(BaseModel):
    """菜单响应"""
    id: int
    name: str
    code: str
    path: Optional[str] = None
    component: Optional[str] = None
    icon: Optional[str] = None
    order_num: int
    menu_type: str
    parent_id: Optional[int] = None
    is_visible: bool
    is_cache: bool
    is_affix: bool
    description: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class MenuTreeResponse(BaseModel):
    """菜单树形响应"""
    id: int
    name: str
    code: str
    path: Optional[str] = None
    component: Optional[str] = None
    icon: Optional[str] = None
    order_num: int
    menu_type: str
    parent_id: Optional[int] = None
    is_visible: bool
    is_cache: bool
    is_affix: bool
    description: Optional[str] = None
    children: list["MenuTreeResponse"] = []

    model_config = {"from_attributes": True}


class MenuWithPermissionsResponse(MenuResponse):
    """带权限标识的菜单响应"""
    permissions: list[str] = []


class AssignMenusRequest(BaseModel):
    """分配菜单请求"""
    menu_ids: list[int]


class RoleMenusResponse(BaseModel):
    """角色菜单响应"""
    role_id: int
    menus: list[MenuResponse]


class UserMenusResponse(BaseModel):
    """用户菜单响应（用于前端动态菜单）"""
    menus: list[MenuTreeResponse]


class MenuPermissionResponse(BaseModel):
    """菜单权限响应"""
    menu_id: int
    menu_code: str
    permissions: list[str]


# 向前引用
MenuTreeResponse.model_rebuild()
