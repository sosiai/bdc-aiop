from collections.abc import Generator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, delete

from app.core.database import engine, init_db
from app.main import app
from app.systems.data_governance.archive.models import Archive, ArchiveBatch


@pytest.fixture(scope="session", autouse=True)
def db() -> Generator[Session, None, None]:
    """初始化测试数据库"""
    init_db()
    with Session(engine) as session:
        yield session
        # 清理测试数据
        statement = delete(Archive)
        session.execute(statement)
        statement = delete(ArchiveBatch)
        session.execute(statement)
        session.commit()


@pytest.fixture(scope="module")
def client() -> Generator[TestClient, None, None]:
    """测试客户端"""
    with TestClient(app) as c:
        yield c


def create_test_batch(session: Session, **kwargs: Any) -> ArchiveBatch:
    """创建测试批次"""
    import uuid
    batch = ArchiveBatch(
        batch_no=kwargs.get("batch_no", f"TEST-{uuid.uuid4().hex[:8]}"),
        batch_name=kwargs.get("batch_name", "测试批次"),
        division_id=kwargs.get("division_id", 1),
        source_type=kwargs.get("source_type", "1100"),
        archive_type=kwargs.get("archive_type"),
        total_count=kwargs.get("total_count", 0),
        status=kwargs.get("status", "PENDING"),
    )
    session.add(batch)
    session.commit()
    session.refresh(batch)
    return batch


def create_test_archive(session: Session, **kwargs: Any) -> Archive:
    """创建测试档案"""
    archive = Archive(
        business_id=kwargs.get("business_id", f"BIZ-{kwargs.get('division_id', 1)}-001"),
        business_type=kwargs.get("business_type", "登记申请"),
        division_id=kwargs.get("division_id", 1),
        archive_type=kwargs.get("archive_type", "买卖合同"),
        batch_id=kwargs.get("batch_id"),
        datasource=kwargs.get("datasource", "1100"),
        page_count=kwargs.get("page_count", 0),
        has_file=kwargs.get("has_file", False),
        file_status=kwargs.get("file_status", "PENDING"),
    )
    session.add(archive)
    session.commit()
    session.refresh(archive)
    return archive
