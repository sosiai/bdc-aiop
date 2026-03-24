"""
API 依赖注入

提供数据库会话、当前用户、权限验证等依赖项
"""

from __future__ import annotations

from collections.abc import Generator
from typing import TYPE_CHECKING, Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from pydantic import ValidationError
from sqlmodel import Session

from app.core import security
from app.core.config import settings
from app.core.db import engine

# OAuth2 密码 Bearer 模式
reusable_oauth2 = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/auth/login",
    auto_error=False,  # 自动错误由依赖处理
)


def get_db() -> Generator[Session, None, None]:
    """获取数据库会话"""
    with Session(engine) as session:
        yield session


# 类型别名
SessionDep = Annotated[Session, Depends(get_db)]
TokenDep = Annotated[str | None, Depends(reusable_oauth2)]


def get_current_user(
    session: SessionDep,
    token: TokenDep,
) -> "PlatformUser":
    """
    获取当前登录用户

    从 JWT token 中解析用户ID，查询数据库获取用户信息
    """
    # 延迟导入避免循环依赖
    from app.platform.auth.models import PlatformUser
    from app.platform.auth.schemas import TokenPayload

    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未提供认证令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[security.ALGORITHM]
        )
        token_data = TokenPayload(**payload)
    except (InvalidTokenError, ValidationError):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="令牌解析失败",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if token_data.type != "access":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="令牌类型不正确，需要 access token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if token_data.sub is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="令牌载荷无效",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # token_data.sub 是字符串形式的 UUID
    user = session.get(PlatformUser, token_data.sub)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户已被禁用",
        )

    return user


def get_current_active_user(
    current_user: Annotated["PlatformUser", Depends(get_current_user)],
) -> "PlatformUser":
    """获取当前活跃用户"""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户已被禁用",
        )
    return current_user


# 类型别名 - 使用字符串引用避免循环导入
CurrentUser = Annotated["PlatformUser", Depends(get_current_user)]
CurrentActiveUser = Annotated["PlatformUser", Depends(get_current_active_user)]


def get_current_active_superuser(
    current_user: CurrentUser,
) -> "PlatformUser":
    """获取当前活跃超级用户"""
    from app.platform.auth.models import PlatformUser

    if not isinstance(current_user, PlatformUser):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不是超级用户",
        )
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足",
        )
    return current_user
