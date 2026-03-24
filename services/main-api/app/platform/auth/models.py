"""
认证模块 - 数据模型

参考文档: docs/04-data-model/data-governance-tables.md
对应表: bdc_user (用户表)
"""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Field, SQLModel


def get_datetime_utc() -> datetime:
    """获取当前 UTC 时间"""
    return datetime.now(timezone.utc)


class PlatformUserBase(SQLModel):
    """用户基础属性"""
    username: str = Field(max_length=50, description="登录账号")
    real_name: str = Field(max_length=50, description="真实姓名")
    email: Optional[str] = Field(default=None, max_length=100, description="邮箱")
    phone: Optional[str] = Field(default=None, max_length=20, description="手机号")
    avatar_url: Optional[str] = Field(default=None, max_length=500, description="头像URL")
    is_active: bool = Field(default=True, description="是否启用")
    is_superuser: bool = Field(default=False, description="是否超级用户")


class PlatformUserCreate(PlatformUserBase):
    """用户创建 Schema"""
    password: str = Field(min_length=8, max_length=128, description="密码")


class PlatformUserUpdate(SQLModel):
    """用户更新 Schema"""
    real_name: Optional[str] = Field(default=None, max_length=50)
    email: Optional[str] = Field(default=None, max_length=100)
    phone: Optional[str] = Field(default=None, max_length=20)
    avatar_url: Optional[str] = Field(default=None, max_length=500)
    is_active: Optional[bool] = None


class PlatformUser(PlatformUserBase, table=True):
    """
    用户表 (bdc_user)

    索引: PRIMARY KEY (id), UNIQUE (username), INDEX (username)
    """
    __tablename__ = "bdc_user"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    username: str = Field(max_length=50, unique=True, index=True)
    hashed_password: str = Field(max_length=255, description="密码哈希")
    last_login_at: Optional[datetime] = Field(
        default=None,
        description="最后登录时间"
    )
    last_login_ip: Optional[str] = Field(
        default=None,
        max_length=45,
        description="最后登录IP"
    )
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="更新时间"
    )


class PlatformUserPublic(PlatformUserBase):
    """用户公开信息（API 响应）"""
    id: int
    last_login_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
