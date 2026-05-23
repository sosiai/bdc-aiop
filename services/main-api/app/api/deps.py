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
) -> "PlatformUser | User":
    """
    获取当前登录用户

    从 JWT token 中解析用户ID，查询数据库获取用户信息
    """
    # 延迟导入避免循环依赖
    from app.models import User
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

    user = None
    sub = token_data.sub
    if sub.isdigit():
        user = session.get(PlatformUser, int(sub))
    if not user:
        user = session.get(User, sub)
    if not user and not sub.isdigit():
        # 兼容历史 token 中的数字字符串
        user = session.get(PlatformUser, sub)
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
    current_user: Annotated["PlatformUser | User", Depends(get_current_user)],
) -> "PlatformUser | User":
    """获取当前活跃用户"""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户已被禁用",
        )
    return current_user


# 类型别名 - 使用字符串引用避免循环导入
CurrentUser = Annotated["PlatformUser | User", Depends(get_current_user)]
CurrentActiveUser = Annotated["PlatformUser | User", Depends(get_current_active_user)]


def get_current_active_superuser(
    current_user: CurrentUser,
) -> "PlatformUser | User":
    """获取当前活跃超级用户"""
    if not getattr(current_user, "is_superuser", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足",
        )
    return current_user


async def check_permission(
    session: "Session",
    current_user: "PlatformUser | User",
    required_permission: str,
) -> bool:
    """
    检查用户是否拥有特定权限

    - 超级用户拥有所有权限
    - 普通用户通过其角色关联的权限进行校验
    """
    from app.models import User
    from app.platform.auth.models import PlatformUser
    from app.platform.rbac import crud as rbac_crud

    if isinstance(current_user, User):
        return bool(current_user.is_superuser)
    if not isinstance(current_user, PlatformUser):
        return False

    # 超级用户拥有所有权限
    if current_user.is_superuser:
        return True

    # 获取用户所有权限
    _, permissions = rbac_crud.get_user_roles_and_permissions(
        session=session, user_id=current_user.id
    )
    perm_codes = [p.perm_code for p in permissions]
    return required_permission in perm_codes


class RequirePermission:
    """
    权限检查依赖项

    用法:
        @router.get("/xxx", dependencies=[RequirePermission("dg:ocr:submit")])
        async def xxx():
            ...

    或作为Depends:
        async def endpoint(
            _: None = Depends(RequirePermission("dg:ocr:submit"))
        ):
            ...
    """

    def __init__(self, permission: str):
        self.permission = permission

    async def __call__(
        self,
        session: SessionDep,
        current_user: CurrentUser,
    ) -> None:
        """验证用户权限，权限不足时抛出 403"""
        has_permission = await check_permission(
            session=session,
            current_user=current_user,
            required_permission=self.permission,
        )
        if not has_permission:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"权限不足，需要: {self.permission}",
            )


# 权限检查依赖工厂函数
def require_permission(permission: str):
    """权限检查依赖工厂函数"""
    return Depends(RequirePermission(permission))
