"""
API 依赖注入
"""
from typing import Annotated, AsyncGenerator, Optional

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.core.mq import mq_producer


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """数据库会话依赖"""
    async for session in get_session():
        yield session


# 类型别名
DBSession = Annotated[AsyncSession, Depends(get_db)]


async def get_current_user_id(
    x_user_id: Optional[str] = Header(None, description="用户ID"),
    x_division_ids: Optional[str] = Header(None, description="用户可访问的区县ID列表，逗号分隔"),
) -> dict:
    """
    获取当前用户信息

    从请求头中获取用户ID和可访问的区县ID列表
    - x_user_id: 用户ID
    - x_division_ids: 用户可访问的区县ID列表，逗号分隔

    返回:
        dict: 包含 user_id 和 division_ids 的字典
    """
    user_id = None
    division_ids: list[int] = []

    if x_user_id:
        try:
            user_id = int(x_user_id)
        except ValueError:
            pass

    if x_division_ids:
        try:
            division_ids = [int(d.strip()) for d in x_division_ids.split(",") if d.strip()]
        except ValueError:
            pass

    return {
        "user_id": user_id,
        "division_ids": division_ids,
    }


# 类型别名
CurrentUserInfo = Annotated[dict, Depends(get_current_user_id)]
