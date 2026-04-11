"""
Archive-API 数据库模块

负责数据库连接和会话管理
"""

from collections.abc import Generator
from typing import Any

from sqlmodel import Session, SQLModel, create_engine

from app.core.config import settings

# 创建数据库引擎
engine = create_engine(
    str(settings.SQLALCHEMY_DATABASE_URI),
    echo=settings.ENVIRONMENT == "local",
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)


def init_db() -> None:
    """初始化数据库，创建所有表"""
    SQLModel.metadata.create_all(engine)


def get_db() -> Generator[Session, None, None]:
    """获取数据库会话"""
    with Session(engine) as session:
        yield session
