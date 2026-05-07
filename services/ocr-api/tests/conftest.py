"""
OCR API 测试配置和 Fixtures
"""
import asyncio
from datetime import datetime, timedelta, timezone
from typing import AsyncGenerator
from unittest.mock import AsyncMock, MagicMock

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel

from app.core.db import get_session
from app.main import app
from app.models import (
    ModelProvider,
    OcrTask,
    OcrSubtask,
    SubtaskStatus,
    TaskStatus,
    TaskType,
)


# 测试数据库 URL（使用 Docker 部署的 PostgreSQL，复用 bdc_aiop 数据库）
TEST_DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/bdc_aiop"


# 是否在测试后清理数据（生产数据库应关闭）
CLEANUP_AFTER_TESTS = False


@pytest_asyncio.fixture(scope="function")
async def test_engine():
    """创建测试数据库引擎"""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
    )

    yield engine

    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def test_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """创建测试数据库会话"""
    async_session = sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    session = async_session()

    yield session

    await session.close()


@pytest_asyncio.fixture(scope="function")
async def db_session(test_session: AsyncSession):
    """提供数据库会话并确保清理"""
    yield test_session
    try:
        await test_session.rollback()
    except Exception:
        pass


@pytest.fixture
def mock_archive_client():
    """模拟档案客户端"""
    mock = AsyncMock()
    mock.get_archive.return_value = {
        "id": 1,
        "business_id": "BIZ-001",
        "division_id": 1,
        "has_file": True,
    }
    mock.get_archives_by_batch.return_value = [
        {"id": 1, "has_file": True},
        {"id": 2, "has_file": True},
    ]
    mock.get_archives_with_files_batch.return_value = {
        1: {"archive": {"id": 1, "has_file": True}, "files": [{"file_path": "/test/file1.pdf"}]},
        2: {"archive": {"id": 2, "has_file": True}, "files": [{"file_path": "/test/file2.pdf"}]},
    }
    mock.get_archive_files.return_value = [
        {"file_path": "/test/file1.pdf"},
        {"file_path": "/test/file2.pdf"},
    ]
    return mock


@pytest.fixture
def mock_mq_producer():
    """模拟 MQ 生产者"""
    mock = AsyncMock()
    mock.publish_task.return_value = "test-message-id"
    mock.connect.return_value = None
    mock.disconnect.return_value = None
    return mock


@pytest_asyncio.fixture
async def sample_ocr_task_with_subtasks(test_session: AsyncSession) -> OcrTask:
    """
    创建带10个子任务的 OCR 任务

    用于测试任务进度、统计等场景
    """
    task = OcrTask(
        task_no="OCR-TEST-001",
        task_type=TaskType.BATCH,
        priority="NORMAL",
        template_id=1,
        status=TaskStatus.PROCESSING,
        total_count=10,
        completed_count=3,
        failed_count=1,
        progress=40.0,
        division_id=1,
        concurrency=5,
        created_at=datetime.utcnow(),
        started_at=datetime.utcnow(),
    )
    test_session.add(task)
    await test_session.flush()

    # 创建10个子任务
    subtask_statuses = [
        SubtaskStatus.COMPLETED,  # 3个已完成
        SubtaskStatus.COMPLETED,
        SubtaskStatus.COMPLETED,
        SubtaskStatus.PROCESSING,  # 2个处理中
        SubtaskStatus.PROCESSING,
        SubtaskStatus.FAILED,  # 1个失败
        SubtaskStatus.PENDING,  # 4个待处理
        SubtaskStatus.PENDING,
        SubtaskStatus.PENDING,
        SubtaskStatus.PENDING,
    ]

    for i, status in enumerate(subtask_statuses):
        subtask = OcrSubtask(
            task_id=task.id,
            subtask_no=f"SUB-{task.id}-{i+1}",
            business_id=f"BIZ-{i+1}",
            archive_id=i + 1,
            archive_type="买卖合同",
            template_version_id=1,
            status=status,
            queue_name="ocr.priority.normal",
            message_id=f"msg-{i+1}",
            started_at=datetime.utcnow() if status in (SubtaskStatus.PROCESSING, SubtaskStatus.COMPLETED) else None,
            completed_at=datetime.utcnow() if status == SubtaskStatus.COMPLETED else None,
            processing_time_ms=1000 + i * 100 if status == SubtaskStatus.COMPLETED else None,
        )
        test_session.add(subtask)

    await test_session.flush()
    await test_session.refresh(task)

    return task


@pytest_asyncio.fixture
async def historical_tasks(test_session: AsyncSession) -> list[OcrTask]:
    """
    创建7天历史任务数据

    用于测试统计趋势等场景
    """
    tasks = []
    now = datetime.utcnow()

    for day_offset in range(7):
        # 每天创建不同状态的任务
        task_date = now - timedelta(days=day_offset)

        task = OcrTask(
            task_no=f"OCR-HIST-{day_offset}",
            task_type=TaskType.BATCH,
            priority="NORMAL",
            template_id=1,
            status=TaskStatus.COMPLETED,
            total_count=5,
            completed_count=5,
            failed_count=0,
            progress=100.0,
            division_id=1,
            concurrency=5,
            created_at=task_date,
            started_at=task_date,
            completed_at=task_date + timedelta(minutes=10),
        )
        test_session.add(task)
        tasks.append(task)

    # 添加一个失败的任务
    failed_task = OcrTask(
        task_no="OCR-HIST-FAILED",
        task_type=TaskType.BATCH,
        priority="HIGH",
        template_id=1,
        status=TaskStatus.FAILED,
        total_count=3,
        completed_count=2,
        failed_count=1,
        progress=66.67,
        division_id=1,
        concurrency=5,
        created_at=now - timedelta(days=3),
        started_at=now - timedelta(days=3),
        completed_at=now - timedelta(days=3) + timedelta(minutes=5),
    )
    test_session.add(failed_task)
    tasks.append(failed_task)

    await test_session.flush()

    # 为每个任务创建子任务
    for task in tasks:
        for i in range(task.total_count):
            subtask = OcrSubtask(
                task_id=task.id,
                subtask_no=f"SUB-{task.id}-{i+1}",
                business_id=f"BIZ-HIST-{task.id}-{i+1}",
                archive_id=task.id * 10 + i,
                archive_type="买卖合同",
                template_version_id=1,
                status=SubtaskStatus.COMPLETED if task.status == TaskStatus.COMPLETED else SubtaskStatus.FAILED,
                queue_name="ocr.priority.normal",
                message_id=f"msg-hist-{task.id}-{i+1}",
                started_at=task.started_at,
                completed_at=task.completed_at,
                processing_time_ms=1000,
            )
            test_session.add(subtask)

    await test_session.flush()
    return tasks


@pytest_asyncio.fixture
def auth_headers() -> dict:
    """认证请求头"""
    return {
        "x-user-id": "1",
        "x-division-ids": "1,2,3",
    }


@pytest.fixture
def test_client() -> TestClient:
    """同步测试客户端"""
    with TestClient(app) as client:
        yield client


@pytest_asyncio.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """异步测试客户端"""
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        yield client
