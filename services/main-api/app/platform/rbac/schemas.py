"""
RBAC 模块 - Pydantic Schema

定义 API 请求/响应数据结构
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ============================================================================
# Division (区县) Schema
# ============================================================================

class DivisionResponse(BaseModel):
    """区县响应"""
    id: int
    division_code: str
    division_name: str
    parent_id: Optional[int] = None
    level: int
    is_active: bool
    sort_order: int
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class DivisionTreeResponse(BaseModel):
    """区县树形响应"""
    id: int
    division_code: str
    division_name: str
    parent_id: Optional[int] = None
    level: int
    is_active: bool
    sort_order: int
    children: list["DivisionTreeResponse"] = []

    model_config = {"from_attributes": True}


# ============================================================================
# Role (角色) Schema
# ============================================================================

class RoleResponse(BaseModel):
    """角色响应"""
    id: int
    role_code: str
    role_name: str
    description: Optional[str] = None
    is_system: bool
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class RoleWithPermissionsResponse(RoleResponse):
    """带权限的角色响应"""
    permissions: list["PermissionResponse"] = []

    model_config = {"from_attributes": True}


# ============================================================================
# Permission (权限) Schema
# ============================================================================

class PermissionResponse(BaseModel):
    """权限响应"""
    id: int
    perm_code: str
    perm_name: str
    resource_type: str
    action: str
    description: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class PermissionGroupedResponse(BaseModel):
    """按资源分组的权限响应"""
    resource_type: str
    actions: list[str]
    permissions: list[PermissionResponse]


# ============================================================================
# RolePermission (角色权限) Schema
# ============================================================================

class AssignPermissionsRequest(BaseModel):
    """分配权限请求"""
    permission_ids: list[int] = Field(description="权限ID列表")


class RolePermissionsResponse(BaseModel):
    """角色权限响应"""
    role_id: int
    permissions: list[PermissionResponse]


# ============================================================================
# UserDivision (用户区县) Schema
# ============================================================================

class UserDivisionResponse(BaseModel):
    """用户区县关联响应"""
    id: int
    user_id: int
    division_id: int
    role_id: Optional[int] = None
    is_primary: bool
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class AssignDivisionsRequest(BaseModel):
    """分配区县请求"""
    divisions: list["DivisionAssignItem"] = []


class DivisionAssignItem(BaseModel):
    """区县分配项"""
    division_id: int
    role_id: Optional[int] = None
    is_primary: bool = False


# ============================================================================
# 用户权限信息 Schema
# ============================================================================

class UserPermissionsResponse(BaseModel):
    """用户权限信息响应"""
    user_id: int
    divisions: list["UserDivisionWithRoleResponse"]
    roles: list[RoleResponse]
    permissions: list[PermissionResponse]


class UserDivisionWithRoleResponse(BaseModel):
    """带角色信息的用户区县"""
    id: int
    division_id: int
    division_name: str
    role_id: Optional[int] = None
    role_name: Optional[str] = None
    is_primary: bool

    model_config = {"from_attributes": True}


# ============================================================================
# UserRole (用户角色) Schema
# ============================================================================

class AssignRolesRequest(BaseModel):
    """分配角色请求"""
    role_ids: list[int] = Field(description="角色ID列表")


class UserRolesResponse(BaseModel):
    """用户角色响应"""
    user_id: int
    roles: list[RoleResponse]


# ============================================================================
# CRUD 通用 Schema
# ============================================================================

class PaginatedResponse(BaseModel):
    """分页响应基础"""
    total: int
    page: int
    page_size: int
    items: list


# 向前引用
DivisionTreeResponse.model_rebuild()
AssignDivisionsRequest.model_rebuild()


# ============================================================================
# UserGroup (用户组) Schema
# ============================================================================

class UserGroupResponse(BaseModel):
    """用户组响应"""
    id: int
    group_name: str
    group_code: Optional[str] = None
    description: Optional[str] = None
    is_active: bool
    created_by: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class UserGroupListResponse(BaseModel):
    """用户组列表响应"""
    success: bool = True
    data: list[UserGroupResponse]
    total: int


class AssignUsersToGroupRequest(BaseModel):
    """分配用户到用户组请求"""
    user_ids: list[int] = Field(description="用户ID列表")


class AddUsersToGroupRequest(BaseModel):
    """添加用户到用户组请求"""
    user_ids: list[int] = Field(description="要添加的用户ID列表")


class RemoveUsersFromGroupRequest(BaseModel):
    """从用户组移除用户请求"""
    user_ids: list[int] = Field(description="要移除的用户ID列表")


class UserGroupWithUsersResponse(BaseModel):
    """用户组及成员响应"""
    group: UserGroupResponse
    user_ids: list[int]
