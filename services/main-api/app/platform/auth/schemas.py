"""
认证模块 - Pydantic Schema

定义 API 请求/响应数据结构
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class Token(BaseModel):
    """访问令牌响应"""
    access_token: str = Field(description="JWT 访问令牌")
    refresh_token: Optional[str] = Field(default=None, description="刷新令牌")
    token_type: str = Field(default="bearer", description="令牌类型")
    expires_in: int = Field(description="过期时间（秒）")


class TokenPayload(BaseModel):
    """JWT 载荷"""
    sub: Optional[str] = Field(default=None, description="用户ID")
    exp: Optional[int] = Field(default=None, description="过期时间戳")
    type: str = Field(default="access", description="令牌类型: access/refresh")


class LoginRequest(BaseModel):
    """登录请求"""
    username: str = Field(min_length=1, max_length=50, description="用户名")
    password: str = Field(min_length=1, description="密码")


class RefreshTokenRequest(BaseModel):
    """刷新令牌请求"""
    refresh_token: str = Field(description="刷新令牌")


class LogoutResponse(BaseModel):
    """登出响应"""
    message: str = Field(default="登出成功")


class ChangePasswordRequest(BaseModel):
    """修改密码请求"""
    old_password: str = Field(min_length=8, max_length=128, description="旧密码")
    new_password: str = Field(min_length=8, max_length=128, description="新密码")


class UserProfileResponse(BaseModel):
    """用户资料响应"""
    id: str
    username: str
    real_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    is_active: bool
    is_superuser: bool = False
    last_login_at: Optional[datetime] = None
    last_login_ip: Optional[str] = None
    created_at: Optional[datetime] = None
