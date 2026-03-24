"""共享基础模型

跨服务共享的 SQLModel 基类，包含：
- UUID 主键
- 软删除字段 (is_deleted, deleted_at)
- UTC 时间戳 (created_at, updated_at)
"""

import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import DateTime
from sqlalchemy.types import TypeDecorator
from sqlmodel import Field, SQLModel


def get_datetime_utc() -> datetime:
    """返回 UTC 时间（timezone-naive，用于数据库存储）"""
    return datetime.utcnow()


class JSONType(TypeDecorator):
    """JSON类型适配器，支持 PostgreSQL JSON"""

    impl = Any
    cache_ok = True

    def process_result_value(self, value: Any, dialect: Any) -> Any:
        return value


class TimestampMixin(SQLModel):
    """时间戳混入

    自动填充 created_at 和 updated_at
    """

    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        nullable=False,
    )
    updated_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        nullable=False,
    )


class SoftDeleteMixin(SQLModel):
    """软删除混入

    提供 is_deleted 和 deleted_at 字段
    """

    is_deleted: bool = Field(default=False, nullable=False)
    deleted_at: datetime | None = Field(default=None, nullable=True)


class BaseModel(SQLModel):
    """共享基础模型

    包含：
    - UUID 主键（自动生成）
    - 时间戳混入
    - 软删除混入

    所有跨服务共享的模型应继承此基类
    """

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
    )

