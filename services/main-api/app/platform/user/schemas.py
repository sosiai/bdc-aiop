"""
用户管理模块 - Pydantic Schema

定义用户管理相关的 API 请求/响应数据结构
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


# ============================================================================
# 用户相关 Schema
# ============================================================================

class UserCreate(BaseModel):
    """用户创建请求"""
    username: str = Field(min_length=3, max_length=50, description="登录账号")
    password: str = Field(min_length=8, max_length=128, description="密码")
    real_name: str = Field(min_length=1, max_length=50, description="真实姓名")
    email: Optional[str] = Field(default=None, max_length=100, description="邮箱")
    phone: Optional[str] = Field(default=None, max_length=20, description="手机号")
    avatar_url: Optional[str] = Field(default=None, max_length=500, description="头像URL")
    is_active: bool = Field(default=True, description="是否启用")


class UserUpdate(BaseModel):
    """用户更新请求"""
    real_name: Optional[str] = Field(default=None, max_length=50)
    email: Optional[str] = Field(default=None, max_length=100)
    phone: Optional[str] = Field(default=None, max_length=20)
    avatar_url: Optional[str] = Field(default=None, max_length=500)
    is_active: Optional[bool] = None


class UserPasswordUpdate(BaseModel):
    """用户密码更新请求"""
    password: str = Field(min_length=8, max_length=128, description="新密码")


class UserResponse(BaseModel):
    """用户响应"""
    id: int
    username: str
    real_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    is_active: bool
    last_login_at: Optional[datetime] = None
    last_login_ip: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class UserListResponse(BaseModel):
    """用户列表响应"""
    total: int
    page: int
    page_size: int
    items: list[UserResponse]


class UserWithDivisionsResponse(UserResponse):
    """带区县信息的用户响应"""
    divisions: list["UserDivisionSimple"] = []

    model_config = {"from_attributes": True}


class UserDivisionSimple(BaseModel):
    """用户区县简化信息"""
    division_id: int
    division_name: str
    role_id: Optional[int] = None
    role_name: Optional[str] = None
    is_primary: bool

    model_config = {"from_attributes": True}


# ============================================================================
# 用户状态枚举
# ============================================================================

class UserStatus(str):
    """用户状态"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    LOCKED = "locked"


# ============================================================================
# 批量操作 Schema
# ============================================================================

class BatchUserStatusUpdate(BaseModel):
    """批量更新用户状态"""
    user_ids: list[int] = Field(description="用户ID列表")
    is_active: bool = Field(description="是否启用")


class BatchUserDelete(BaseModel):
    """批量删除用户"""
    user_ids: list[int] = Field(description="用户ID列表")


# 向前引用
UserWithDivisionsResponse.model_rebuild()
