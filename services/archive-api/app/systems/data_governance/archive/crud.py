"""
档案管理模块 - CRUD 操作

提供档案批次、档案、档案文件、业务来源的数据库操作
"""

from datetime import datetime, timezone
from typing import Any, Optional

from sqlmodel import Session, select

from app.systems.data_governance.archive.models import (
    Archive,
    ArchiveBatch,
    ArchiveBatchStatus,
    ArchiveFile,
    ArchiveFileStatus,
    ArchiveType,
    BusinessSource,
)


def get_datetime_utc() -> datetime:
    """获取当前 UTC 时间"""
    return datetime.now(timezone.utc)


def _resolve_archive_type_values(*, session: Session, archive_type: str) -> list[str]:
    """将 archive_type 参数解析为所有等价的 type_code 列表。

    bdc_archive.archive_type 中可能存的是旧 code（如 REGISTER_APPLICATION）、
    新 code（如 djsqs）或中文名称。通过 bdc_archive_type 表按 type_name
    桥接所有等价 code，确保精确匹配能命中历史数据。
    """
    values = {archive_type}
    row = session.exec(
        select(ArchiveType).where(ArchiveType.type_code == archive_type)
    ).first()
    if row:
        values.add(row.type_name)
        # 找到所有共享同一 type_name 的 code（新旧 code 互相桥接）
        siblings = session.exec(
            select(ArchiveType.type_code).where(
                ArchiveType.type_name == row.type_name
            )
        ).all()
        values.update(siblings)
    return list(values)


# ============================================================================
# ArchiveBatch (档案批次) CRUD
# ============================================================================

def create_archive_batch(*, session: Session, batch_in: dict) -> ArchiveBatch:
    """创建档案批次"""
    batch = ArchiveBatch(**batch_in)
    session.add(batch)
    session.commit()
    session.refresh(batch)
    return batch


def get_archive_batch(*, session: Session, batch_id: int) -> ArchiveBatch | None:
    """获取档案批次"""
    statement = select(ArchiveBatch).where(
        ArchiveBatch.id == batch_id,
        ArchiveBatch.is_deleted.is_(False),
    )
    return session.exec(statement).first()


def get_archive_batch_by_no(*, session: Session, batch_no: str) -> ArchiveBatch | None:
    """根据批次号获取档案批次"""
    statement = select(ArchiveBatch).where(
        ArchiveBatch.batch_no == batch_no,
        ArchiveBatch.is_deleted.is_(False),
    )
    return session.exec(statement).first()


def get_archive_batches(
    *,
    session: Session,
    skip: int = 0,
    limit: int = 20,
    division_id: int | None = None,
    status: str | None = None,
    archive_type: str | None = None,
) -> tuple[list[ArchiveBatch], int]:
    """获取档案批次列表"""
    resolved_types = (
        _resolve_archive_type_values(session=session, archive_type=archive_type)
        if archive_type is not None
        else None
    )
    statement = select(ArchiveBatch).where(ArchiveBatch.is_deleted.is_(False))

    if division_id is not None:
        statement = statement.where(ArchiveBatch.division_id == division_id)
    if status is not None:
        statement = statement.where(ArchiveBatch.status == status)
    if resolved_types is not None:
        statement = statement.where(ArchiveBatch.archive_type.in_(resolved_types))

    # 计数
    count_statement = select(ArchiveBatch).where(ArchiveBatch.is_deleted.is_(False))
    if division_id is not None:
        count_statement = count_statement.where(ArchiveBatch.division_id == division_id)
    if status is not None:
        count_statement = count_statement.where(ArchiveBatch.status == status)
    if resolved_types is not None:
        count_statement = count_statement.where(
            ArchiveBatch.archive_type.in_(resolved_types)
        )
    total = len(session.exec(count_statement).all())

    # 分页
    statement = statement.order_by(ArchiveBatch.created_at.desc()).offset(skip).limit(limit)
    batches = list(session.exec(statement).all())

    return batches, total


def update_archive_batch(
    *, session: Session, batch: ArchiveBatch, batch_in: dict
) -> ArchiveBatch:
    """更新档案批次"""
    batch.sqlmodel_update(batch_in)
    session.add(batch)
    session.commit()
    session.refresh(batch)
    return batch


def delete_archive_batch(*, session: Session, batch_id: int) -> bool:
    """软删除档案批次及其档案、文件、业务来源"""
    batch = get_archive_batch(session=session, batch_id=batch_id)
    if batch:
        now = get_datetime_utc()
        batch.is_deleted = True
        batch.deleted_at = now
        batch.updated_at = now
        session.add(batch)

        archives = session.exec(
            select(Archive).where(
                Archive.batch_id == batch_id,
                Archive.is_deleted.is_(False),
            )
        ).all()
        for archive in archives:
            archive.is_deleted = True
            archive.deleted_at = now
            archive.updated_at = now
            session.add(archive)
            files = session.exec(
                select(ArchiveFile).where(
                    ArchiveFile.archive_id == archive.id,
                    ArchiveFile.is_deleted.is_(False),
                )
            ).all()
            for file_record in files:
                file_record.is_deleted = True
                file_record.deleted_at = now
                file_record.updated_at = now
                session.add(file_record)

        sources = session.exec(
            select(BusinessSource).where(
                BusinessSource.batch_id == batch_id,
                BusinessSource.is_deleted.is_(False),
            )
        ).all()
        for source in sources:
            source.is_deleted = True
            source.deleted_at = now
            source.updated_at = now
            session.add(source)

        session.commit()
        return True
    return False


# ============================================================================
# Archive (档案) CRUD
# ============================================================================

def create_archive(*, session: Session, archive_in: dict) -> Archive:
    """创建档案"""
    archive = Archive(**archive_in)
    session.add(archive)
    session.commit()
    session.refresh(archive)
    return archive


def get_archive(*, session: Session, archive_id: int) -> Archive | None:
    """获取档案"""
    statement = select(Archive).where(
        Archive.id == archive_id,
        Archive.is_deleted.is_(False),
    )
    return session.exec(statement).first()


def get_archives(
    *,
    session: Session,
    skip: int = 0,
    limit: int = 20,
    division_id: int | None = None,
    batch_id: int | None = None,
    archive_type: str | None = None,
    file_status: str | None = None,
    datasource: str | None = None,
    business_id: str | None = None,
    has_file: bool | None = None,
) -> tuple[list[Archive], int]:
    """获取档案列表"""
    resolved_types = (
        _resolve_archive_type_values(session=session, archive_type=archive_type)
        if archive_type is not None
        else None
    )
    statement = select(Archive).where(Archive.is_deleted.is_(False))

    if division_id is not None:
        statement = statement.where(Archive.division_id == division_id)
    if batch_id is not None:
        statement = statement.where(Archive.batch_id == batch_id)
    if resolved_types is not None:
        statement = statement.where(Archive.archive_type.in_(resolved_types))
    if file_status is not None:
        statement = statement.where(Archive.file_status == file_status)
    if datasource is not None:
        statement = statement.where(Archive.datasource == datasource)
    if business_id is not None:
        statement = statement.where(Archive.business_id == business_id)
    if has_file is not None:
        statement = statement.where(Archive.has_file == has_file)

    # 计数
    count_statement = select(Archive).where(Archive.is_deleted.is_(False))
    if division_id is not None:
        count_statement = count_statement.where(Archive.division_id == division_id)
    if batch_id is not None:
        count_statement = count_statement.where(Archive.batch_id == batch_id)
    if resolved_types is not None:
        count_statement = count_statement.where(
            Archive.archive_type.in_(resolved_types)
        )
    if file_status is not None:
        count_statement = count_statement.where(Archive.file_status == file_status)
    if datasource is not None:
        count_statement = count_statement.where(Archive.datasource == datasource)
    if business_id is not None:
        count_statement = count_statement.where(Archive.business_id == business_id)
    if has_file is not None:
        count_statement = count_statement.where(Archive.has_file == has_file)
    total = len(session.exec(count_statement).all())

    # 分页
    statement = statement.order_by(Archive.created_at.desc()).offset(skip).limit(limit)
    archives = list(session.exec(statement).all())

    return archives, total


def get_pending_archives(
    *, session: Session, batch_id: int, limit: int = 100
) -> list[Archive]:
    """获取待处理的档案列表"""
    statement = select(Archive).where(
        Archive.batch_id == batch_id,
        Archive.file_status == ArchiveFileStatus.PENDING,
        Archive.has_file == True,
        Archive.is_deleted.is_(False),
    ).limit(limit)
    return list(session.exec(statement).all())


def update_archive(
    *, session: Session, archive: Archive, archive_in: dict
) -> Archive:
    """更新档案"""
    archive.sqlmodel_update(archive_in)
    session.add(archive)
    session.commit()
    session.refresh(archive)
    return archive


def delete_archive(*, session: Session, archive_id: int) -> bool:
    """软删除档案及其文件"""
    archive = get_archive(session=session, archive_id=archive_id)
    if archive:
        now = get_datetime_utc()
        archive.is_deleted = True
        archive.deleted_at = now
        archive.updated_at = now
        session.add(archive)
        files = session.exec(
            select(ArchiveFile).where(
                ArchiveFile.archive_id == archive_id,
                ArchiveFile.is_deleted.is_(False),
            )
        ).all()
        for file_record in files:
            file_record.is_deleted = True
            file_record.deleted_at = now
            file_record.updated_at = now
            session.add(file_record)
        session.commit()
        return True
    return False


# ============================================================================
# ArchiveFile (档案文件) CRUD
# ============================================================================

def create_archive_file(*, session: Session, file_in: dict) -> ArchiveFile:
    """创建档案文件记录"""
    if file_in.get("division_id") is None:
        archive_id = file_in.get("archive_id")
        if archive_id is not None:
            archive = get_archive(session=session, archive_id=archive_id)
            file_in["division_id"] = archive.division_id if archive else 0
        else:
            file_in["division_id"] = 0
    file_record = ArchiveFile(**file_in)
    session.add(file_record)
    session.commit()
    session.refresh(file_record)
    return file_record


def get_archive_file(*, session: Session, file_id: int) -> ArchiveFile | None:
    """获取档案文件"""
    statement = select(ArchiveFile).where(
        ArchiveFile.id == file_id,
        ArchiveFile.is_deleted.is_(False),
    )
    return session.exec(statement).first()


def get_archive_file_by_uuid(*, session: Session, file_uuid: str) -> ArchiveFile | None:
    """根据 UUID 获取档案文件"""
    statement = select(ArchiveFile).where(
        ArchiveFile.file_uuid == file_uuid,
        ArchiveFile.is_deleted.is_(False),
    )
    return session.exec(statement).first()


def get_archive_files(
    *, session: Session, archive_id: int, skip: int = 0, limit: int = 50
) -> tuple[list[ArchiveFile], int]:
    """获取档案的所有文件（分页）"""
    statement = select(ArchiveFile).where(
        ArchiveFile.archive_id == archive_id,
        ArchiveFile.is_deleted.is_(False),
    ).order_by(ArchiveFile.page_number)
    # 获取总数
    total = len(session.exec(statement).all())
    # 分页
    statement = statement.offset(skip).limit(limit)
    files = list(session.exec(statement).all())
    return files, total


def update_archive_file(
    *, session: Session, file_record: ArchiveFile, file_in: dict
) -> ArchiveFile:
    """更新档案文件"""
    file_record.sqlmodel_update(file_in)
    session.add(file_record)
    session.commit()
    session.refresh(file_record)
    return file_record


def delete_archive_file(*, session: Session, file_id: int) -> bool:
    """软删除档案文件"""
    file_record = get_archive_file(session=session, file_id=file_id)
    if file_record:
        now = get_datetime_utc()
        file_record.is_deleted = True
        file_record.deleted_at = now
        file_record.updated_at = now
        session.add(file_record)
        session.commit()
        return True
    return False


def delete_archive_files_by_archive(*, session: Session, archive_id: int) -> int:
    """软删除档案的所有文件"""
    statement = select(ArchiveFile).where(
        ArchiveFile.archive_id == archive_id,
        ArchiveFile.is_deleted.is_(False),
    )
    files = session.exec(statement).all()
    count = 0
    now = get_datetime_utc()
    for f in files:
        f.is_deleted = True
        f.deleted_at = now
        f.updated_at = now
        session.add(f)
        count += 1
    session.commit()
    return count


# ============================================================================
# BusinessSource (业务来源) CRUD
# ============================================================================

def create_business_source(*, session: Session, source_in: dict) -> BusinessSource:
    """创建业务来源"""
    source = BusinessSource(**source_in)
    session.add(source)
    session.commit()
    session.refresh(source)
    return source


def get_business_source(*, session: Session, source_id: int) -> BusinessSource | None:
    """获取业务来源"""
    statement = select(BusinessSource).where(
        BusinessSource.id == source_id,
        BusinessSource.is_deleted.is_(False),
    )
    return session.exec(statement).first()


def get_business_sources(
    *, session: Session, batch_id: int
) -> list[BusinessSource]:
    """获取批次的所有业务来源"""
    statement = select(BusinessSource).where(
        BusinessSource.batch_id == batch_id,
        BusinessSource.is_deleted.is_(False),
    )
    return list(session.exec(statement).all())


def get_business_sources_paginated(
    *,
    session: Session,
    skip: int = 0,
    limit: int = 20,
    division_id: int | None = None,
    batch_id: int | None = None,
    business_id: str | None = None,
    business_type: str | None = None,
    datasource: str | None = None,
) -> tuple[list[BusinessSource], int]:
    """分页获取业务来源列表"""
    statement = select(BusinessSource).where(BusinessSource.is_deleted.is_(False))

    if division_id is not None:
        statement = statement.where(BusinessSource.division_id == division_id)
    if batch_id is not None:
        statement = statement.where(BusinessSource.batch_id == batch_id)
    if business_id is not None:
        statement = statement.where(BusinessSource.business_id == business_id)
    if business_type is not None:
        statement = statement.where(BusinessSource.business_type == business_type)
    if datasource is not None:
        statement = statement.where(BusinessSource.datasource == datasource)

    # 计数
    count_statement = select(BusinessSource).where(
        BusinessSource.is_deleted.is_(False)
    )
    if division_id is not None:
        count_statement = count_statement.where(
            BusinessSource.division_id == division_id
        )
    if batch_id is not None:
        count_statement = count_statement.where(BusinessSource.batch_id == batch_id)
    if business_id is not None:
        count_statement = count_statement.where(
            BusinessSource.business_id == business_id
        )
    if business_type is not None:
        count_statement = count_statement.where(
            BusinessSource.business_type == business_type
        )
    if datasource is not None:
        count_statement = count_statement.where(
            BusinessSource.datasource == datasource
        )
    total = len(session.exec(count_statement).all())

    # 分页
    statement = statement.order_by(BusinessSource.created_at.desc()).offset(skip).limit(limit)
    items = list(session.exec(statement).all())

    return items, total


def update_business_source(
    *, session: Session, source: BusinessSource, source_in: dict
) -> BusinessSource:
    """更新业务来源"""
    source.sqlmodel_update(source_in)
    session.add(source)
    session.commit()
    session.refresh(source)
    return source


def mark_archive_generated(
    *, session: Session, batch_id: int, business_ids: list[str]
) -> int:
    """标记业务来源已生成档案"""
    statement = select(BusinessSource).where(
        BusinessSource.batch_id == batch_id,
        BusinessSource.business_id.in_(business_ids),
        BusinessSource.is_deleted.is_(False),
    )
    sources = session.exec(statement).all()
    count = 0
    for s in sources:
        s.is_archive_gen = True
        session.add(s)
        count += 1
    session.commit()
    return count


def get_batch_stats(*, session: Session, batch_id: int) -> dict:
    """
    获取批次统计信息

    优先从 batch 表的缓存字段读取，减少 COUNT 查询
    仅在缓存字段为空时执行全量 COUNT 查询
    """
    from sqlalchemy import func, distinct
    from app.systems.data_governance.archive.models import ArchiveFile, ArchiveBatch

    batch = session.get(ArchiveBatch, batch_id)
    if not batch:
        return None

    # 如果有缓存统计，优先使用缓存
    if batch.processed_count > 0:
        no_file_stmt = select(func.count(Archive.id)).where(
            Archive.batch_id == batch_id,
            Archive.has_file == False,
            Archive.is_deleted == False,
        )
        no_file_count = session.exec(no_file_stmt).first() or 0

        return {
            "batch_id": batch_id,
            "business_count": batch.total_count,
            "archive_type_count": 0,
            "file_count": batch.total_count,
            "preprocessed_count": batch.success_count or 0,
            "pending_count": max(0, batch.total_count - batch.processed_count),
            "failed_count": batch.failed_count or 0,
            "no_file_count": batch.no_file_count or no_file_count,
            "version": batch.last_progress_at.isoformat() if batch.last_progress_at else "",
        }

    # 首次查询，使用 COUNT 查询（缓存为空时）
    # 1. 业务来源数量
    business_stmt = select(func.count(BusinessSource.id)).where(
        BusinessSource.batch_id == batch_id,
        BusinessSource.is_deleted.is_(False),
    )
    business_count = session.exec(business_stmt).first() or 0

    # 2. 档案类型数量 (distinct archive_type)
    archive_type_stmt = select(func.count(distinct(Archive.archive_type))).where(
        Archive.batch_id == batch_id,
        Archive.is_deleted.is_(False),
    )
    archive_type_count = session.exec(archive_type_stmt).first() or 0

    # 3. 文件总数 (关联 archive -> archive_file)
    file_stmt = select(func.count(ArchiveFile.id)).join(
        Archive, ArchiveFile.archive_id == Archive.id
    ).where(
        Archive.batch_id == batch_id,
        Archive.is_deleted.is_(False),
        ArchiveFile.is_deleted.is_(False),
    )
    file_count = session.exec(file_stmt).first() or 0

    # 4. 已预处理文件数
    preprocessed_stmt = select(func.count(ArchiveFile.id)).join(
        Archive, ArchiveFile.archive_id == Archive.id
    ).where(
        Archive.batch_id == batch_id,
        Archive.is_deleted.is_(False),
        ArchiveFile.is_deleted.is_(False),
        ArchiveFile.is_preprocessed == True
    )
    preprocessed_count = session.exec(preprocessed_stmt).first() or 0

    # 5. 待处理文件数 (file_status = PENDING)
    pending_stmt = select(func.count(ArchiveFile.id)).join(
        Archive, ArchiveFile.archive_id == Archive.id
    ).where(
        Archive.batch_id == batch_id,
        Archive.is_deleted.is_(False),
        ArchiveFile.is_deleted.is_(False),
        Archive.file_status == ArchiveFileStatus.PENDING
    )
    pending_count = session.exec(pending_stmt).first() or 0

    # 6. 预处理失败文件数 (file_status = FAILED)
    failed_stmt = select(func.count(ArchiveFile.id)).join(
        Archive, ArchiveFile.archive_id == Archive.id
    ).where(
        Archive.batch_id == batch_id,
        Archive.is_deleted.is_(False),
        ArchiveFile.is_deleted.is_(False),
        Archive.file_status == ArchiveFileStatus.FAILED
    )
    failed_count = session.exec(failed_stmt).first() or 0

    # 7. 无档案文件数
    no_file_stmt = select(func.count(Archive.id)).where(
        Archive.batch_id == batch_id,
        Archive.has_file == False,
        Archive.is_deleted == False,
    )
    no_file_count = session.exec(no_file_stmt).first() or 0

    return {
        "batch_id": batch_id,
        "business_count": business_count,
        "archive_type_count": archive_type_count,
        "file_count": file_count,
        "preprocessed_count": preprocessed_count,
        "pending_count": pending_count,
        "failed_count": failed_count,
        "no_file_count": no_file_count,
        "version": "",
    }
