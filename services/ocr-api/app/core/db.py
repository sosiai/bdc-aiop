from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel

from app.core.config import settings

# 异步引擎
engine = create_async_engine(
    str(settings.SQLALCHEMY_DATABASE_URI),
    echo=False,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

# 异步会话工厂
async_session_factory = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def init_db() -> None:
    """初始化数据库连接"""
    # Tables should be created with Alembic migrations
    # For development, uncomment the following to auto-create tables:
    # async with engine.begin() as conn:
    #     await conn.run_sync(SQLModel.metadata.create_all)
    await ensure_prompt_template_compatibility()


async def ensure_prompt_template_compatibility() -> None:
    """兼容早期 main-api 创建的提示词模板表结构。"""
    async with engine.begin() as conn:
        await conn.execute(
            text("ALTER TABLE bdc_prompt_template ADD COLUMN IF NOT EXISTS name VARCHAR(100)")
        )
        await conn.execute(
            text(
                "UPDATE bdc_prompt_template "
                "SET name = COALESCE(name, template_name, '未命名模板') "
                "WHERE name IS NULL"
            )
        )
        await conn.execute(
            text(
                "ALTER TABLE bdc_prompt_template "
                "ADD COLUMN IF NOT EXISTS description VARCHAR(500)"
            )
        )
        await conn.execute(
            text("ALTER TABLE bdc_prompt_template ADD COLUMN IF NOT EXISTS system_prompt TEXT")
        )
        await conn.execute(
            text(
                "UPDATE bdc_prompt_template "
                "SET system_prompt = COALESCE(system_prompt, content, '') "
                "WHERE system_prompt IS NULL"
            )
        )
        await conn.execute(
            text("ALTER TABLE bdc_prompt_template ADD COLUMN IF NOT EXISTS user_prompt TEXT")
        )
        await conn.execute(
            text(
                "ALTER TABLE bdc_prompt_template "
                "ADD COLUMN IF NOT EXISTS category VARCHAR(20) DEFAULT 'user'"
            )
        )
        await conn.execute(
            text(
                "UPDATE bdc_prompt_template "
                "SET category = COALESCE("
                "category, "
                "CASE WHEN template_type IN ('system', 'user') THEN template_type ELSE 'user' END"
                ") "
                "WHERE category IS NULL"
            )
        )
        await conn.execute(
            text(
                "ALTER TABLE bdc_prompt_template "
                "ADD COLUMN IF NOT EXISTS is_default BOOLEAN NOT NULL DEFAULT FALSE"
            )
        )
        await conn.execute(
            text(
                "ALTER TABLE bdc_prompt_template "
                "ADD COLUMN IF NOT EXISTS is_active BOOLEAN NOT NULL DEFAULT TRUE"
            )
        )
        await conn.execute(
            text(
                "ALTER TABLE bdc_prompt_template "
                "ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN NOT NULL DEFAULT FALSE"
            )
        )
        await conn.execute(
            text("ALTER TABLE bdc_prompt_template ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP")
        )
        await conn.execute(
            text(
                "CREATE INDEX IF NOT EXISTS ix_bdc_prompt_template_category "
                "ON bdc_prompt_template (category)"
            )
        )
        await conn.execute(
            text(
                "CREATE INDEX IF NOT EXISTS ix_bdc_prompt_template_is_deleted "
                "ON bdc_prompt_template (is_deleted)"
            )
        )
        await conn.execute(
            text(
                "ALTER TABLE bdc_alert_rule "
                "ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN NOT NULL DEFAULT FALSE"
            )
        )
        await conn.execute(
            text("ALTER TABLE bdc_alert_rule ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP")
        )
        await conn.execute(
            text(
                "CREATE INDEX IF NOT EXISTS ix_bdc_alert_rule_is_deleted "
                "ON bdc_alert_rule (is_deleted)"
            )
        )
        await conn.execute(
            text("ALTER TABLE bdc_alert_record ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP")
        )
        await conn.execute(
            text(
                "UPDATE bdc_alert_record "
                "SET updated_at = COALESCE(updated_at, created_at, now()) "
                "WHERE updated_at IS NULL"
            )
        )


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """获取数据库会话的依赖注入"""
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


@asynccontextmanager
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """上下文管理器方式的数据库会话"""
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
