#!/usr/bin/env python3
"""
初始化 OCR API 数据库表
"""
import asyncio
import sys
from pathlib import Path

# 添加 ocr-api 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "services" / "ocr-api"))

from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel import SQLModel
from app.core.config import settings
from app.models import *  # noqa: F401, F403 导入所有模型


async def init_db():
    """创建所有 OCR 相关表"""
    print(f"Connecting to database: {settings.SQLALCHEMY_DATABASE_URI}")
    engine = create_async_engine(
        str(settings.SQLALCHEMY_DATABASE_URI),
        echo=True,
    )
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    await engine.dispose()
    print("OCR tables created successfully!")


if __name__ == "__main__":
    asyncio.run(init_db())
