"""
API 依赖注入
"""
import uuid
from typing import Annotated, AsyncGenerator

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
