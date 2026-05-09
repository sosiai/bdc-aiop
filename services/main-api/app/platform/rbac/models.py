"""
RBAC 模块 - 数据模型

参考文档: docs/04-data-model/data-governance-tables.md
对应表:
- bdc_division (区县表)
- bdc_role (角色表)
- bdc_permission (权限表)
- bdc_role_permission (角色权限关联表)
- bdc_user_division (用户区县关联表)
"""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Field, Relationship, SQLModel


def get_datetime_utc() -> datetime:
    """获取当前 UTC 时间"""
    return datetime.now(timezone.utc)


# ============================================================================
# 区县表 (bdc_division)
# ============================================================================

class DivisionBase(SQLModel):
    """区县基础属性"""
    division_code: str = Field(max_length=20, description="区县编码，如 HD")
    division_name: str = Field(max_length=100, description="区县名称，如 海淀区")
    parent_id: Optional[int] = Field(default=None, description="父级区县ID")
    level: int = Field(default=1, description="层级：1-市，2-区，3-街道")
    is_active: bool = Field(default=True, description="是否启用")
    sort_order: int = Field(default=0, description="排序号")


class DivisionCreate(DivisionBase):
    """区县创建 Schema"""
    pass


class DivisionUpdate(SQLModel):
    """区县更新 Schema"""
    division_code: Optional[str] = None
    division_name: Optional[str] = None
    parent_id: Optional[int] = None
    level: Optional[int] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None


class Division(DivisionBase, table=True):
    """
    区县表 (bdc_division)

    索引: PRIMARY KEY (id), UNIQUE (division_code)
    """
    __tablename__ = "bdc_division"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="更新时间"
    )
    is_deleted: bool = Field(default=False, description="是否软删除")
    deleted_at: Optional[datetime] = Field(default=None, description="删除时间")


class DivisionPublic(DivisionBase):
    """区县公开信息"""
    id: int
    created_at: Optional[datetime] = None


# ============================================================================
# 角色表 (bdc_role)
# ============================================================================

class RoleBase(SQLModel):
    """角色基础属性"""
    role_code: str = Field(max_length=50, description="角色编码")
    role_name: str = Field(max_length=100, description="角色名称")
    description: Optional[str] = Field(default=None, description="角色描述")
    is_system: bool = Field(default=False, description="是否系统内置角色")


class RoleCreate(RoleBase):
    """角色创建 Schema"""
    pass


class RoleUpdate(SQLModel):
    """角色更新 Schema"""
    role_code: Optional[str] = None
    role_name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class Role(RoleBase, table=True):
    """
    角色表 (bdc_role)

    索引: PRIMARY KEY (id), UNIQUE (role_code), INDEX (role_code)
    """
    __tablename__ = "bdc_role"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="更新时间"
    )
    is_deleted: bool = Field(default=False, description="是否软删除")
    deleted_at: Optional[datetime] = Field(default=None, description="删除时间")


class RolePublic(RoleBase):
    """角色公开信息"""
    id: int
    created_at: Optional[datetime] = None


# ============================================================================
# 权限表 (bdc_permission)
# ============================================================================

class PermissionBase(SQLModel):
    """权限基础属性"""
    perm_code: str = Field(max_length=100, description="权限编码，如 dg:ocr:submit")
    perm_name: str = Field(max_length=100, description="权限名称")
    resource_type: str = Field(max_length=50, description="资源类型，如 ocr、template")
    action: str = Field(max_length=50, description="操作类型，如 create、read、update、delete")
    description: Optional[str] = Field(default=None, description="权限描述")


class PermissionCreate(PermissionBase):
    """权限创建 Schema"""
    pass


class PermissionUpdate(SQLModel):
    """权限更新 Schema"""
    perm_code: Optional[str] = None
    perm_name: Optional[str] = None
    resource_type: Optional[str] = None
    action: Optional[str] = None
    description: Optional[str] = None


class Permission(PermissionBase, table=True):
    """
    权限表 (bdc_permission)

    索引: PRIMARY KEY (id), UNIQUE (perm_code), INDEX (perm_code)
    """
    __tablename__ = "bdc_permission"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    is_deleted: bool = Field(default=False, description="是否软删除")
    deleted_at: Optional[datetime] = Field(default=None, description="删除时间")


class PermissionPublic(PermissionBase):
    """权限公开信息"""
    id: int
    created_at: Optional[datetime] = None


# ============================================================================
# 角色-权限关联表 (bdc_role_permission)
# ============================================================================

class RolePermissionBase(SQLModel):
    """角色权限关联基础属性"""
    role_id: int = Field(description="角色ID")
    permission_id: int = Field(description="权限ID")


class RolePermissionCreate(RolePermissionBase):
    """角色权限关联创建 Schema"""
    pass


class RolePermission(RolePermissionBase, table=True):
    """
    角色-权限关联表 (bdc_role_permission)

    索引: PRIMARY KEY (id), UNIQUE (role_id, permission_id), INDEX (role_id)
    """
    __tablename__ = "bdc_role_permission"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )


# ============================================================================
# 用户-区县关联表 (bdc_user_division)
# ============================================================================

class UserDivisionBase(SQLModel):
    """用户区县关联基础属性"""
    user_id: int = Field(description="用户ID")
    division_id: int = Field(description="区县ID")
    role_id: Optional[int] = Field(default=None, description="在该区县的角色ID")
    is_primary: bool = Field(default=False, description="是否主区县")


class UserDivisionCreate(UserDivisionBase):
    """用户区县关联创建 Schema"""
    pass


class UserDivision(UserDivisionBase, table=True):
    """
    用户-区县关联表 (bdc_user_division)

    索引: PRIMARY KEY (id), UNIQUE (user_id, division_id), INDEX (user_id), INDEX (division_id)
    """
    __tablename__ = "bdc_user_division"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )


class UserDivisionPublic(UserDivisionBase):
    """用户区县关联公开信息"""
    id: int
    created_at: Optional[datetime] = None


# ============================================================================
# 用户-角色关联表 (bdc_user_role)
# ============================================================================

class UserRoleBase(SQLModel):
    """用户角色关联基础属性"""
    user_id: int = Field(description="用户ID")
    role_id: int = Field(description="角色ID")


class UserRoleCreate(UserRoleBase):
    """用户角色关联创建 Schema"""
    pass


class UserRole(UserRoleBase, table=True):
    """
    用户-角色关联表 (bdc_user_role)

    索引: PRIMARY KEY (id), UNIQUE (user_id, role_id), INDEX (user_id), INDEX (role_id)
    """
    __tablename__ = "bdc_user_role"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )


class UserRolePublic(UserRoleBase):
    """用户角色关联公开信息"""
    id: int
    created_at: Optional[datetime] = None


# ============================================================================
# 用户组 (UserGroup)
# ============================================================================

class UserGroupBase(SQLModel):
    """用户组基础属性"""
    group_name: str = Field(max_length=100, description="组名称")
    group_code: Optional[str] = Field(default=None, max_length=50, description="组编码")
    description: Optional[str] = Field(default=None, max_length=500, description="描述")
    is_active: bool = Field(default=True, description="是否启用")


class UserGroupCreate(UserGroupBase):
    """用户组创建 Schema"""
    user_ids: Optional[list[int]] = Field(default=None, description="初始用户ID列表")


class UserGroupUpdate(SQLModel):
    """用户组更新 Schema"""
    group_name: Optional[str] = None
    group_code: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class UserGroup(UserGroupBase, table=True):
    """
    用户组表 (bdc_user_group)
    """
    __tablename__ = "bdc_user_group"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_by: Optional[int] = Field(default=None, description="创建人")
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default=None,
        description="更新时间"
    )
    is_deleted: bool = Field(default=False, description="是否软删除")
    deleted_at: Optional[datetime] = Field(default=None, description="删除时间")


class UserGroupPublic(UserGroupBase):
    """用户组公开信息"""
    id: int
    created_by: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


# ============================================================================
# 用户-用户组关联表 (bdc_user_user_group)
# ============================================================================

class UserUserGroupBase(SQLModel):
    """用户用户组关联基础属性"""
    user_id: int = Field(description="用户ID")
    group_id: int = Field(description="用户组ID")


class UserUserGroupCreate(UserUserGroupBase):
    """用户用户组关联创建 Schema"""
    pass


class UserUserGroup(UserUserGroupBase, table=True):
    """
    用户用户组关联表 (bdc_user_user_group)
    """
    __tablename__ = "bdc_user_user_group"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
