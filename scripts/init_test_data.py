#!/usr/bin/env python3
"""
插入测试数据到 archive 表
"""
import sys
from pathlib import Path

# 添加 archive-api 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "services" / "archive-api"))

from sqlmodel import Session, SQLModel
from app.core.database import engine
from app.core.database import init_db
from app.systems.data_governance.archive.models import Archive, ArchiveBatch


def init_tables():
    """创建所有表"""
    SQLModel.metadata.create_all(engine)
    print("Tables created")


def init_test_data():
    """插入测试数据"""
    with Session(engine) as session:
        # 创建批次
        batch1 = ArchiveBatch(
            batch_no="BATCH-2024-001",
            batch_name="2024年第一批",
            division_id=1,
            source_type="1100",
            archive_type="买卖合同",
            total_count=3,
            status="COMPLETED",
        )
        batch2 = ArchiveBatch(
            batch_no="BATCH-2024-002",
            batch_name="2024年第二批",
            division_id=1,
            source_type="2020",
            archive_type="产权证",
            total_count=2,
            status="PROCESSING",
        )
        session.add(batch1)
        session.add(batch2)
        session.commit()

        # 刷新以获取 batch.id
        session.refresh(batch1)
        session.refresh(batch2)

        # 创建档案
        archives = [
            Archive(
                business_id="2024-001",
                business_type="买卖合同",
                division_id=1,
                archive_type="买卖合同",
                batch_id=batch1.id,
                archive_code="MJ-2024-001",
                archive_title="房屋买卖合同",
                datasource="1100",
                page_count=5,
                has_file=True,
                file_status="COMPLETED",
            ),
            Archive(
                business_id="2024-002",
                business_type="产权证",
                division_id=1,
                archive_type="产权证",
                batch_id=batch1.id,
                archive_code="CQ-2024-002",
                archive_title="不动产权证",
                datasource="1100",
                page_count=3,
                has_file=True,
                file_status="COMPLETED",
            ),
            Archive(
                business_id="2024-003",
                business_type="登记申请书",
                division_id=1,
                archive_type="登记申请书",
                batch_id=batch1.id,
                archive_code="SQ-2024-003",
                archive_title="不动产登记申请书",
                datasource="1100",
                page_count=8,
                has_file=True,
                file_status="COMPLETED",
            ),
            Archive(
                business_id="2024-004",
                business_type="买卖合同",
                division_id=1,
                archive_type="买卖合同",
                batch_id=batch2.id,
                archive_code="MJ-2024-004",
                archive_title="房屋买卖合同",
                datasource="2020",
                page_count=6,
                has_file=True,
                file_status="PROCESSING",
            ),
        ]

        for archive in archives:
            session.add(archive)

        session.commit()
        print(f"Created {len(archives)} archives and 2 batches")


if __name__ == "__main__":
    init_tables()
    init_test_data()
