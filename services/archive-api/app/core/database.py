"""
Archive-API 数据库模块

负责数据库连接和会话管理
"""

from collections.abc import Generator
from typing import Any

from sqlalchemy import text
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

SOFT_DELETE_TABLES = (
    "bdc_archive_batch",
    "bdc_archive",
    "bdc_archive_file",
    "bdc_business_source",
    "bdc_verification_task",
)


def ensure_soft_delete_columns() -> None:
    """幂等补齐软删除列，兼容已存在但未迁移的本地/测试数据库。"""
    with engine.begin() as conn:
        for table in SOFT_DELETE_TABLES:
            conn.execute(
                text(
                    f"ALTER TABLE {table} "
                    "ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN NOT NULL DEFAULT FALSE"
                )
            )
            conn.execute(
                text(f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP")
            )
            conn.execute(
                text(
                    f"CREATE INDEX IF NOT EXISTS ix_{table}_is_deleted "
                    f"ON {table} (is_deleted)"
                )
            )


def init_db() -> None:
    """初始化数据库，创建所有表"""
    SQLModel.metadata.create_all(engine)
    ensure_soft_delete_columns()


def get_db() -> Generator[Session, None, None]:
    """获取数据库会话"""
    with Session(engine) as session:
        yield session
