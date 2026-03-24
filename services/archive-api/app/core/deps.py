"""
Archive-API 依赖注入

提供数据库会话、存储管理器、MQ生产者等依赖项
"""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from sqlmodel import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.mq_producer import MQProducer, mq_producer
from app.core.storage import StorageManager, storage_manager


def get_storage() -> StorageManager:
    """获取存储管理器"""
    return storage_manager


def get_mq() -> MQProducer:
    """获取 MQ 生产者"""
    return mq_producer


async def verify_internal_token(
    x_internal_token: str | None = Header(None, description="内部服务调用令牌"),
) -> bool:
    """
    验证内部服务调用令牌

    用于 main-api 调用 archive-api 时的身份验证
    """
    if x_internal_token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="缺少内部调用令牌",
        )
    if x_internal_token != settings.INTERNAL_SECRET_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无效的内部调用令牌",
        )
    return True


# 类型别名
SessionDep = Annotated[Session, Depends(get_db)]
StorageDep = Annotated[StorageManager, Depends(get_storage)]
MQDep = Annotated[MQProducer, Depends(get_mq)]
InternalAuthDep = Annotated[bool, Depends(verify_internal_token)]
