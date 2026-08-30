"""
档案管理 API 路由
"""
import uuid
from typing import Any, Optional

from fastapi import APIRouter, HTTPException, Query, UploadFile, File, status, Response
from sqlmodel import Session

from app.core.deps import SessionDep
from app.core.external_db import external_db_manager
from app.core.mq_producer import mq_producer
from app.core.storage import storage_manager
from app.systems.data_governance.archive import crud as archive_crud
from app.systems.data_governance.archive.models import ArchiveFileStatus, BusinessSource
from app.systems.data_governance.archive.schemas import (
    ArchiveBatchCreateRequest,
    ArchiveBatchResponse,
    ArchiveBatchUpdateRequest,
    ArchiveCreateRequest,
    ArchiveFileResponse,
    ArchiveFileUploadResponse,
    ArchivePreprocessRequest,
    ArchivePreprocessResponse,
    ArchiveResponse,
    ArchiveUpdateRequest,
    BatchDeleteRequest,
    BatchDeleteResponse,
    BatchDownloadRequest,
    BatchImportResponse,
    BatchPreprocessRequest,
    BatchPreprocessResponse,
    BatchStatsResponse,
    BatchStatusUpdateRequest,
    BatchTriggerResponse,
    BusinessSourceCreateRequest,
    BusinessSourceResponse,
    DataSourcePreviewRequest,
    DataSourcePreviewResponse,
    DataSourceImportRequest,
    PaginatedArchiveBatchResponse,
    PaginatedArchiveResponse,
    PaginatedArchiveFileResponse,
    PaginatedBusinessSourceResponse,
)

router = APIRouter(prefix="/dg/archive", tags=["Archive"])


# ============================================================================
# 档案批次 (Archive Batch) 路由
# ============================================================================

@router.post("/batches", response_model=ArchiveBatchResponse, status_code=status.HTTP_201_CREATED)
async def create_batch(
    session: SessionDep,
    batch_data: ArchiveBatchCreateRequest,
) -> ArchiveBatchResponse:
    """创建档案批次"""
    batch_dict = batch_data.model_dump()
    # 自动生成 batch_no 如果未提供
    if not batch_dict.get("batch_no"):
        batch_dict["batch_no"] = f"BATCH-{uuid.uuid4().hex[:12].upper()}"
    batch = archive_crud.create_archive_batch(session=session, batch_in=batch_dict)
    return ArchiveBatchResponse.model_validate(batch)


@router.get("/batches", response_model=PaginatedArchiveBatchResponse)
async def list_batches(
    session: SessionDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    division_id: Optional[int] = None,
    status: Optional[str] = None,
    archive_type: Optional[str] = None,
) -> PaginatedArchiveBatchResponse:
    """获取档案批次列表"""
    skip = (page - 1) * page_size
    batches, total = archive_crud.get_archive_batches(
        session=session,
        skip=skip,
        limit=page_size,
        division_id=division_id,
        status=status,
        archive_type=archive_type,
    )
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0
    return PaginatedArchiveBatchResponse(
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        items=[ArchiveBatchResponse.model_validate(b) for b in batches],
    )


@router.get("/batches/{batch_id}", response_model=ArchiveBatchResponse)
async def get_batch(
    session: SessionDep,
    batch_id: int,
) -> ArchiveBatchResponse:
    """获取批次详情"""
    batch = archive_crud.get_archive_batch(session=session, batch_id=batch_id)
    if not batch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="批次不存在")
    return ArchiveBatchResponse.model_validate(batch)


@router.get("/batches/{batch_id}/stats", response_model=BatchStatsResponse)
async def get_batch_stats(
    session: SessionDep,
    batch_id: int,
) -> BatchStatsResponse:
    """获取批次统计信息"""
    batch = archive_crud.get_archive_batch(session=session, batch_id=batch_id)
    if not batch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="批次不存在")
    stats = archive_crud.get_batch_stats(session=session, batch_id=batch_id)
    if stats is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="批次不存在")
    return BatchStatsResponse(**stats)


@router.put("/batches/{batch_id}", response_model=ArchiveBatchResponse)
async def update_batch(
    session: SessionDep,
    batch_id: int,
    batch_data: ArchiveBatchUpdateRequest,
) -> ArchiveBatchResponse:
    """更新批次"""
    batch = archive_crud.get_archive_batch(session=session, batch_id=batch_id)
    if not batch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="批次不存在")
    updated = archive_crud.update_archive_batch(session=session, batch=batch, batch_in=batch_data.model_dump(exclude_unset=True))
    return ArchiveBatchResponse.model_validate(updated)


@router.delete("/batches/{batch_id}")
async def delete_batch(
    session: SessionDep,
    batch_id: int,
) -> dict:
    """删除批次"""
    success = archive_crud.delete_archive_batch(session=session, batch_id=batch_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="批次不存在")
    return {"success": True, "message": "批次删除成功"}


# ============================================================================
# 档案 (Archive) 路由
# ============================================================================

@router.post("", response_model=ArchiveResponse, status_code=status.HTTP_201_CREATED)
async def create_archive(
    session: SessionDep,
    archive_data: ArchiveCreateRequest,
) -> ArchiveResponse:
    """创建档案"""
    archive = archive_crud.create_archive(session=session, archive_in=archive_data.model_dump())
    return ArchiveResponse.model_validate(archive)


@router.get("", response_model=PaginatedArchiveResponse)
async def list_archives(
    session: SessionDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    batch_id: Optional[int] = None,
    division_id: Optional[int] = None,
    archive_type: Optional[str] = None,
    business_id: Optional[str] = None,
    has_file: Optional[bool] = None,
) -> PaginatedArchiveResponse:
    """获取档案列表"""
    skip = (page - 1) * page_size
    archives, total = archive_crud.get_archives(
        session=session,
        skip=skip,
        limit=page_size,
        batch_id=batch_id,
        division_id=division_id,
        archive_type=archive_type,
        business_id=business_id,
        has_file=has_file,
    )
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0
    return PaginatedArchiveResponse(
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        items=[ArchiveResponse.model_validate(a) for a in archives],
    )


# ============================================================================
# 业务来源 (Business Source) 路由
# 注意：这些路由必须在 /{archive_id} 之前注册，避免路径参数误匹配
# ============================================================================


@router.get("/business-sources", response_model=PaginatedBusinessSourceResponse)
async def list_business_sources(
    session: SessionDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    division_id: Optional[int] = None,
    batch_id: Optional[int] = None,
    business_id: Optional[str] = None,
    business_type: Optional[str] = None,
    datasource: Optional[str] = None,
) -> PaginatedBusinessSourceResponse:
    """分页获取业务来源列表"""
    skip = (page - 1) * page_size
    items, total = archive_crud.get_business_sources_paginated(
        session=session,
        skip=skip,
        limit=page_size,
        division_id=division_id,
        batch_id=batch_id,
        business_id=business_id,
        business_type=business_type,
        datasource=datasource,
    )
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0
    return PaginatedBusinessSourceResponse(
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        items=[BusinessSourceResponse.model_validate(s) for s in items],
    )


@router.get("/datasources", response_model=list[BusinessSourceResponse])
async def list_datasources(
    session: SessionDep,
) -> list[BusinessSourceResponse]:
    """获取所有业务来源列表"""
    sources = archive_crud.get_business_sources(session=session)
    return [BusinessSourceResponse.model_validate(s) for s in sources]


@router.post("/datasources", response_model=BusinessSourceResponse, status_code=status.HTTP_201_CREATED)
async def create_datasource(
    session: SessionDep,
    request: BusinessSourceCreateRequest,
) -> BusinessSourceResponse:
    """创建业务来源"""
    source = archive_crud.create_business_source(
        session=session,
        source_in=request.model_dump(),
    )
    return BusinessSourceResponse.model_validate(source)


@router.get("/datasources/{source_id}", response_model=BusinessSourceResponse)
async def get_datasource(
    session: SessionDep,
    source_id: int,
) -> BusinessSourceResponse:
    """获取业务来源详情"""
    source = archive_crud.get_business_source(session=session, source_id=source_id)
    if not source:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="业务来源不存在")
    return BusinessSourceResponse.model_validate(source)


@router.get("/{archive_id}", response_model=ArchiveResponse)
async def get_archive(
    session: SessionDep,
    archive_id: int,
) -> ArchiveResponse:
    """获取档案详情"""
    archive = archive_crud.get_archive(session=session, archive_id=archive_id)
    if not archive:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="档案不存在")
    return ArchiveResponse.model_validate(archive)


@router.put("/{archive_id}", response_model=ArchiveResponse)
async def update_archive(
    session: SessionDep,
    archive_id: int,
    archive_data: ArchiveUpdateRequest,
) -> ArchiveResponse:
    """更新档案"""
    archive = archive_crud.get_archive(session=session, archive_id=archive_id)
    if not archive:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="档案不存在")
    updated = archive_crud.update_archive(session=session, archive=archive, archive_in=archive_data.model_dump(exclude_unset=True))
    return ArchiveResponse.model_validate(updated)


@router.delete("/{archive_id}")
async def delete_archive(
    session: SessionDep,
    archive_id: int,
) -> dict:
    """删除档案"""
    success = archive_crud.delete_archive(session=session, archive_id=archive_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="档案不存在")
    return {"success": True, "message": "档案删除成功"}


# ============================================================================
# 批量操作路由
# ============================================================================

@router.post("/batch-delete", response_model=BatchDeleteResponse)
async def batch_delete_archives(
    session: SessionDep,
    request: BatchDeleteRequest,
) -> BatchDeleteResponse:
    """批量删除档案"""
    deleted_count = 0
    failed_ids = []
    for archive_id in request.archive_ids:
        try:
            success = archive_crud.delete_archive(session=session, archive_id=archive_id)
            if success:
                deleted_count += 1
            else:
                failed_ids.append(archive_id)
        except Exception:
            failed_ids.append(archive_id)
    return BatchDeleteResponse(
        success=len(failed_ids) == 0,
        message=f"批量删除完成，成功 {deleted_count} 个，失败 {len(failed_ids)} 个",
        deleted_count=deleted_count,
        failed_ids=failed_ids,
    )


@router.post("/batch-download")
async def batch_download_archives(
    session: SessionDep,
    request: BatchDownloadRequest,
) -> dict:
    """批量下载档案 - 返回下载信息供前端处理"""
    archives = []
    for archive_id in request.archive_ids:
        archive = archive_crud.get_archive(session=session, archive_id=archive_id)
        if archive:
            files, _ = archive_crud.get_archive_files(session=session, archive_id=archive_id)
            archives.append({
                "id": archive.id,
                "business_id": archive.business_id,
                "archive_type": archive.archive_type,
                "files": [
                    {
                        "file_id": f.id,
                        "file_name": f.file_name,
                        "file_path": f.file_path,
                    }
                    for f in files
                ],
            })
    return {
        "success": True,
        "message": f"准备下载 {len(archives)} 个档案",
        "archives": archives,
    }


# ============================================================================
# 批次操作路由
# ============================================================================

@router.patch("/batches/{batch_id}/status", response_model=ArchiveBatchResponse)
async def update_batch_status(
    session: SessionDep,
    batch_id: int,
    request: BatchStatusUpdateRequest,
) -> ArchiveBatchResponse:
    """更新批次状态"""
    batch = archive_crud.get_archive_batch(session=session, batch_id=batch_id)
    if not batch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="批次不存在")

    valid_statuses = ["PENDING", "PROCESSING", "COMPLETED", "FAILED"]
    if request.status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"无效状态，有效值: {', '.join(valid_statuses)}"
        )

    updated = archive_crud.update_archive_batch(
        session=session,
        batch=batch,
        batch_in={"status": request.status}
    )
    return ArchiveBatchResponse.model_validate(updated)


@router.post("/batches/{batch_id}/import", response_model=BatchImportResponse)
async def import_archives_from_datasource(
    session: SessionDep,
    batch_id: int,
) -> BatchImportResponse:
    """
    从数据源导入档案

    根据批次的 data_source_sql_id 从 bdc_data_source_sql 表获取 SQL 模板，
    连接外部数据库执行查询，将结果批量插入到 bdc_business_source 表。
    支持事务处理，失败时自动回滚。
    """
    batch = archive_crud.get_archive_batch(session=session, batch_id=batch_id)
    if not batch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="批次不存在")

    query_conditions = batch.query_conditions or {}
    imported_count = 0
    failed_count = 0
    failed_business_ids = []

    # 如果批次设置了 data_source_sql_id，则从 SQL 模板执行导入
    if batch.data_source_sql_id:
        from sqlmodel import select
        from app.systems.data_governance.archive.models import DataSourceSql, DataSource

        # 1. 获取 SQL 模板
        sql_template_record = session.get(DataSourceSql, batch.data_source_sql_id)
        if not sql_template_record:
            return BatchImportResponse(
                success=False,
                message=f"SQL模板 {batch.data_source_sql_id} 不存在",
                imported_count=0,
                failed_count=0,
                failed_business_ids=[],
            )

        if not sql_template_record.is_active:
            return BatchImportResponse(
                success=False,
                message=f"SQL模板 {batch.data_source_sql_id} 未启用",
                imported_count=0,
                failed_count=0,
                failed_business_ids=[],
            )

        # 2. 获取数据源配置
        ds_config = session.get(DataSource, sql_template_record.data_source_id)
        if not ds_config:
            return BatchImportResponse(
                success=False,
                message=f"数据源 {sql_template_record.data_source_id} 不存在",
                imported_count=0,
                failed_count=0,
                failed_business_ids=[],
            )

        if not ds_config.is_active:
            return BatchImportResponse(
                success=False,
                message=f"数据源 {sql_template_record.data_source_id} 未启用",
                imported_count=0,
                failed_count=0,
                failed_business_ids=[],
            )

        # 3. 解析 SQL 模板，注入查询条件
        sql = sql_template_record.sql_template
        params: dict[str, Any] = {}

        # 从 query_conditions 中提取参数
        if query_conditions:
            for key, value in query_conditions.items():
                params[key] = value

        # 注入 division_id 过滤（必需）
        sql = external_db_manager.inject_division_filter(
            sql,
            batch.division_id,
            "division_id"
        )
        params["current_division_id"] = batch.division_id

        # 4. 解析 SQL 别名，验证必需字段
        aliases = external_db_manager.parse_sql_aliases(sql)
        missing_required = external_db_manager.validate_required_aliases(aliases)
        if missing_required:
            return BatchImportResponse(
                success=False,
                message=f"SQL缺少必需别名: {', '.join(missing_required)}",
                imported_count=0,
                failed_count=0,
                failed_business_ids=[],
            )

        try:
            # 5. 获取外部数据库引擎并执行查询
            ds_config_dict = ds_config.model_dump()
            engine = external_db_manager.get_engine(ds_config_dict)
            rows = external_db_manager.execute_query(engine, sql, params)

            if not rows:
                # 没有数据，更新批次总数并返回
                archive_crud.update_archive_batch(
                    session=session,
                    batch=batch,
                    batch_in={"total_count": 0}
                )
                return BatchImportResponse(
                    success=True,
                    message="查询结果为空",
                    imported_count=0,
                    failed_count=0,
                    failed_business_ids=[],
                )

            # 6. 批量插入到 bdc_business_source
            # 字段别名到 BusinessSource 字段的映射
            field_mapping = {
                "business_id": "business_id",
                "datasource": "datasource",
                "division_id": "division_id",
                "business_type": "business_type",
                "dyid": "dyid",
                "maintype_id": "maintype_id",
                "maintype_name": "maintype_name",
                "subtype_id": "subtype_id",
                "subtype_name": "subtype_name",
            }

            # 用于批量插入的记录列表
            business_sources_to_insert: list[dict[str, Any]] = []

            for row in rows:
                try:
                    # 构建业务来源记录
                    source_data = dict(row)  # 保留原始数据
                    source_in: dict[str, Any] = {
                        "batch_id": batch_id,
                        "source_data": source_data,
                        "division_id": batch.division_id,
                    }

                    # 映射字段（别名不区分大小写）
                    for alias_key, target_field in field_mapping.items():
                        alias_lower = alias_key.lower()
                        if alias_lower in row:
                            source_in[target_field] = row[alias_lower]
                        elif target_field in ["business_id", "datasource", "division_id", "business_type"]:
                            # 必需字段如果没有值，抛出错误
                            raise ValueError(f"必需字段 {alias_key} 值为空")

                    # 设置默认值
                    if "is_archive_gen" not in source_in:
                        source_in["is_archive_gen"] = False

                    business_sources_to_insert.append(source_in)

                except Exception as row_err:
                    failed_count += 1
                    biz_id = row.get("business_id", "unknown")
                    failed_business_ids.append(str(biz_id))

            # 7. 批量插入（使用事务保证原子性）
            if business_sources_to_insert:
                try:
                    # 直接使用 session.add 而非 crud.create_business_source
                    # 因为 crud 函数内部会 commit，导致事务无法统一回滚
                    for source_in in business_sources_to_insert:
                        source = BusinessSource(**source_in)
                        session.add(source)
                    session.flush()  # 刷入数据库但未提交
                    session.commit()  # 提交事务
                    imported_count = len(business_sources_to_insert)
                except Exception as insert_err:
                    session.rollback()
                    return BatchImportResponse(
                        success=False,
                        message=f"批量插入失败，已回滚: {str(insert_err)}",
                        imported_count=0,
                        failed_count=0,
                        failed_business_ids=[],
                    )

        except Exception as e:
            return BatchImportResponse(
                success=False,
                message=f"查询外部数据源失败: {str(e)}",
                imported_count=imported_count,
                failed_count=failed_count,
                failed_business_ids=failed_business_ids,
            )

    # 更新批次总数
    archive_crud.update_archive_batch(
        session=session,
        batch=batch,
        batch_in={"total_count": imported_count}
    )

    message = f"导入完成，成功 {imported_count} 条"
    if failed_count > 0:
        message += f"，失败 {failed_count} 条"

    return BatchImportResponse(
        success=failed_count == 0,
        message=message,
        imported_count=imported_count,
        failed_count=failed_count,
        failed_business_ids=failed_business_ids,
    )


@router.post("/batches/{batch_id}/trigger", response_model=BatchTriggerResponse)
async def trigger_batch_preprocess(
    session: SessionDep,
    batch_id: int,
) -> BatchTriggerResponse:
    """
    触发批次档案的预处理

    将批次下所有未预处理的档案文件直接执行预处理操作。
    """
    from app.core.preprocessor import PreprocessorService, PreprocessType

    batch = archive_crud.get_archive_batch(session=session, batch_id=batch_id)
    if not batch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="批次不存在")

    # 获取批次下所有档案
    archives, _ = archive_crud.get_archives(
        session=session,
        batch_id=batch_id,
        has_file=True,
    )

    triggered_count = 0
    failed_count = 0

    # 初始化预处理器
    preprocessor = PreprocessorService(
        storage=storage_manager,
        pdf_config={"dpi": 150, "quality": 95},
    )

    for archive in archives:
        files, _ = archive_crud.get_archive_files(session=session, archive_id=archive.id)
        for file in files:
            if not file.is_preprocessed:
                try:
                    # 1. 下载原始文件
                    original_data = storage_manager.download_file(file.file_path)

                    # 2. 预处理
                    result = preprocessor.preprocess_file(
                        file_bytes=original_data,
                        filename=file.file_name,
                        preprocess_type=PreprocessType.AUTO,
                    )

                    # 3. 更新文件记录
                    update_data: dict = {
                        "is_preprocessed": True,
                        "file_path": result.stored_path,
                        "preprocess_params": {
                            "preprocess_type": result.metadata.preprocess_type,
                            "page_count": result.metadata.page_count,
                            "original_size": result.metadata.original_size,
                            "processed_size": result.metadata.processed_size,
                            "compression_strategy": result.metadata.compression_strategy,
                        },
                    }

                    archive_crud.update_archive_file(
                        session=session,
                        file_record=file,
                        file_in=update_data,
                    )

                    triggered_count += 1
                except Exception as e:
                    failed_count += 1
                    # 记录错误但不中断流程
                    print(f"预处理文件失败 archive_file_id={file.id}: {e}")

    # 更新批次状态
    new_status = "COMPLETED" if failed_count == 0 else "PROCESSING"
    archive_crud.update_archive_batch(
        session=session,
        batch=batch,
        batch_in={"status": new_status}
    )

    return BatchTriggerResponse(
        success=True,
        message=f"已完成 {triggered_count} 个文件的预处理，失败 {failed_count} 个",
        triggered_count=triggered_count,
    )


# ============================================================================
# 档案预处理路由
# ============================================================================

@router.post("/archives/{archive_id}/preprocess", response_model=ArchivePreprocessResponse)
async def preprocess_archive(
    session: SessionDep,
    archive_id: int,
    request: ArchivePreprocessRequest = ArchivePreprocessRequest(),
) -> ArchivePreprocessResponse:
    """
    触发单个档案的预处理

    对档案的所有文件执行预处理（PDF转图片/图片压缩）。
    """
    from app.core.preprocessor import PreprocessorService, PreprocessType

    archive = archive_crud.get_archive(session=session, archive_id=archive_id)
    if not archive:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="档案不存在")

    files, _ = archive_crud.get_archive_files(session=session, archive_id=archive_id)

    if not files:
        return ArchivePreprocessResponse(
            success=False,
            message="档案没有文件",
            is_preprocessed=False,
        )

    # 初始化预处理器
    preprocessor = PreprocessorService(
        storage=storage_manager,
        pdf_config={"dpi": request.dpi or 150, "quality": request.quality or 95},
    )

    # 将字符串 preprocess_type 转换为 PreprocessType 枚举
    preprocess_type_map = {
        "pdf_to_image": PreprocessType.PDF_ONLY,
        "image_compress": PreprocessType.IMAGE_ONLY,
        "all": PreprocessType.AUTO,
    }
    preprocess_type_enum = preprocess_type_map.get(request.preprocess_type, PreprocessType.AUTO)

    processed_count = 0
    failed_files = []

    # 更新档案状态为处理中
    archive_crud.update_archive(
        session=session,
        archive=archive,
        archive_in={"file_status": ArchiveFileStatus.PROCESSING}
    )

    for file in files:
        # 跳过已预处理的文件（除非强制重处理）
        if file.is_preprocessed and not request.force:
            continue

        try:
            # 1. 下载原始文件
            original_data = storage_manager.download_file(file.file_path)

            # 2. 预处理
            result = preprocessor.preprocess_file(
                file_bytes=original_data,
                filename=file.file_name,
                preprocess_type=preprocess_type_enum,
            )

            # 3. 获取所有页面路径
            all_paths = result.stored_path.split(",") if result.stored_path else []
            page_count = result.metadata.page_count

            # 如果是多页PDF，创建多个文件记录
            if page_count > 1 and len(all_paths) > 1:
                # 更新第一条记录（第一页）
                first_path = all_paths[0]
                update_data: dict = {
                    "is_preprocessed": True,
                    "page_number": 1,
                    "file_path": first_path,
                    "preprocess_params": {
                        "preprocess_type": request.preprocess_type,
                        "dpi": request.dpi,
                        "quality": request.quality,
                        "page_count": page_count,
                        "original_size": result.metadata.original_size,
                        "processed_size": result.metadata.processed_size,
                        "original_file_id": file.id,
                    },
                }
                archive_crud.update_archive_file(
                    session=session,
                    file_record=file,
                    file_in=update_data,
                )
                processed_count += 1

                # 为第2-N页创建新的文件记录
                for page_idx, page_path in enumerate(all_paths[1:], start=2):
                    new_file_data = {
                        "archive_id": archive.id,
                        "file_uuid": f"{file.file_uuid}_page_{page_idx}",
                        "file_name": file.file_name,
                        "file_path": page_path,
                        "file_size": None,
                        "file_type": "image/jpeg",
                        "page_number": page_idx,
                        "width": None,
                        "height": None,
                        "dpi": request.dpi or 150,
                        "is_preprocessed": True,
                        "preprocess_params": {
                            "preprocess_type": request.preprocess_type,
                            "dpi": request.dpi,
                            "quality": request.quality,
                            "page_count": page_count,
                            "original_size": result.metadata.original_size,
                            "processed_size": result.metadata.processed_size,
                            "original_file_id": file.id,
                        },
                        "storage_location": "minio",
                    }
                    archive_crud.create_archive_file(session=session, file_in=new_file_data)
                    processed_count += 1

                # 更新档案的页数
                current_page_count = archive.page_count or 0
                new_total_pages = current_page_count + page_count - 1
                archive_crud.update_archive(
                    session=session,
                    archive=archive,
                    archive_in={"page_count": new_total_pages}
                )

            else:
                # 单页文件，直接更新记录
                update_data: dict = {
                    "is_preprocessed": True,
                    "preprocess_params": {
                        "preprocess_type": request.preprocess_type,
                        "dpi": request.dpi,
                        "quality": request.quality,
                        "page_count": page_count,
                        "original_size": result.metadata.original_size,
                        "processed_size": result.metadata.processed_size,
                    },
                }

                if all_paths:
                    update_data["file_path"] = all_paths[0]

                archive_crud.update_archive_file(
                    session=session,
                    file_record=file,
                    file_in=update_data,
                )
                processed_count += 1

            # 发送成功统计消息
            await mq_producer.publish_preprocess_stats(
                batch_id=archive.batch_id or 0,
                archive_file_id=file.id,
                success=True,
            )

        except Exception as e:
            failed_files.append({"file_id": file.id, "error": str(e)})
            # 记录失败原因
            archive_crud.update_archive_file(
                session=session,
                file_record=file,
                file_in={"preprocess_fail_reason": str(e)},
            )
            # 发送失败统计消息
            await mq_producer.publish_preprocess_stats(
                batch_id=archive.batch_id or 0,
                archive_file_id=file.id,
                success=False,
            )

    # 更新档案状态
    final_status = ArchiveFileStatus.COMPLETED if not failed_files else ArchiveFileStatus.FAILED
    archive_crud.update_archive(
        session=session,
        archive=archive,
        archive_in={"file_status": final_status}
    )

    message = f"已完成 {processed_count} 个文件的预处理"
    if failed_files:
        message += f"，{len(failed_files)} 个失败"

    return ArchivePreprocessResponse(
        success=len(failed_files) == 0,
        message=message,
        file_id=files[0].id if files else None,
        is_preprocessed=processed_count > 0,
    )


@router.post("/archives/batch-preprocess", response_model=BatchPreprocessResponse)
async def batch_preprocess_archives(
    session: SessionDep,
    request: BatchPreprocessRequest,
) -> BatchPreprocessResponse:
    """
    批量预处理档案文件

    对选定的多个档案执行预处理操作。
    """
    from app.core.preprocessor import PreprocessorService

    processed_count = 0
    failed_count = 0
    failed_archive_ids = []

    # 初始化预处理器
    preprocessor = PreprocessorService(
        storage=storage_manager,
        pdf_config={"dpi": request.dpi or 150, "quality": request.quality or 95},
    )

    # 将字符串 preprocess_type 转换为 PreprocessType 枚举
    preprocess_type_map = {
        "pdf_to_image": PreprocessType.PDF_ONLY,
        "image_compress": PreprocessType.IMAGE_ONLY,
        "all": PreprocessType.AUTO,
    }
    preprocess_type_enum = preprocess_type_map.get(request.preprocess_type, PreprocessType.AUTO)

    for archive_id in request.archive_ids:
        try:
            archive = archive_crud.get_archive(session=session, archive_id=archive_id)
            if not archive:
                failed_archive_ids.append(archive_id)
                failed_count += 1
                continue

            files, _ = archive_crud.get_archive_files(session=session, archive_id=archive_id)

            # 更新档案状态为处理中
            archive_crud.update_archive(
                session=session,
                archive=archive,
                archive_in={"file_status": ArchiveFileStatus.PROCESSING}
            )

            archive_failed = False
            for file in files:
                # 跳过已预处理的文件（除非强制重处理）
                if file.is_preprocessed and not request.force:
                    continue

                try:
                    # 1. 下载原始文件
                    original_data = storage_manager.download_file(file.file_path)

                    # 2. 预处理
                    result = preprocessor.preprocess_file(
                        file_bytes=original_data,
                        filename=file.file_name,
                        preprocess_type=preprocess_type_enum,
                    )

                    # 3. 获取所有页面路径
                    all_paths = result.stored_path.split(",") if result.stored_path else []
                    page_count = result.metadata.page_count

                    # 如果是多页PDF，创建多个文件记录
                    if page_count > 1 and len(all_paths) > 1:
                        # 更新第一条记录（第一页）
                        first_path = all_paths[0]
                        update_data: dict = {
                            "is_preprocessed": True,
                            "page_number": 1,
                            "file_path": first_path,
                            "preprocess_params": {
                                "preprocess_type": request.preprocess_type,
                                "dpi": request.dpi,
                                "quality": request.quality,
                                "page_count": page_count,
                                "original_size": result.metadata.original_size,
                                "processed_size": result.metadata.processed_size,
                                "original_file_id": file.id,
                            },
                        }
                        archive_crud.update_archive_file(
                            session=session,
                            file_record=file,
                            file_in=update_data,
                        )
                        processed_count += 1

                        # 为第2-N页创建新的文件记录
                        for page_idx, page_path in enumerate(all_paths[1:], start=2):
                            new_file_data = {
                                "archive_id": archive.id,
                                "file_uuid": f"{file.file_uuid}_page_{page_idx}",
                                "file_name": file.file_name,
                                "file_path": page_path,
                                "file_size": None,
                                "file_type": "image/jpeg",
                                "page_number": page_idx,
                                "width": None,
                                "height": None,
                                "dpi": request.dpi or 150,
                                "is_preprocessed": True,
                                "preprocess_params": {
                                    "preprocess_type": request.preprocess_type,
                                    "dpi": request.dpi,
                                    "quality": request.quality,
                                    "page_count": page_count,
                                    "original_size": result.metadata.original_size,
                                    "processed_size": result.metadata.processed_size,
                                    "original_file_id": file.id,
                                },
                                "storage_location": "minio",
                            }
                            archive_crud.create_archive_file(session=session, file_in=new_file_data)
                            processed_count += 1

                    else:
                        # 单页文件，直接更新记录
                        update_data: dict = {
                            "is_preprocessed": True,
                            "preprocess_params": {
                                "preprocess_type": request.preprocess_type,
                                "dpi": request.dpi,
                                "quality": request.quality,
                                "page_count": page_count,
                                "original_size": result.metadata.original_size,
                                "processed_size": result.metadata.processed_size,
                            },
                        }

                        if all_paths:
                            update_data["file_path"] = all_paths[0]

                        archive_crud.update_archive_file(
                            session=session,
                            file_record=file,
                            file_in=update_data,
                        )
                        processed_count += 1

                    # 发送成功统计消息
                    await mq_producer.publish_preprocess_stats(
                        batch_id=archive.batch_id or 0,
                        archive_file_id=file.id,
                        success=True,
                    )

                except Exception as e:
                    archive_crud.update_archive_file(
                        session=session,
                        file_record=file,
                        file_in={"preprocess_fail_reason": str(e)},
                    )
                    archive_failed = True

                    # 发送失败统计消息
                    await mq_producer.publish_preprocess_stats(
                        batch_id=archive.batch_id or 0,
                        archive_file_id=file.id,
                        success=False,
                    )

            # 更新档案状态
            final_status = ArchiveFileStatus.COMPLETED if not archive_failed else ArchiveFileStatus.FAILED
            archive_crud.update_archive(
                session=session,
                archive=archive,
                archive_in={"file_status": final_status}
            )

            if archive_failed:
                failed_archive_ids.append(archive_id)
                failed_count += 1

        except Exception as e:
            failed_archive_ids.append(archive_id)
            failed_count += 1

    return BatchPreprocessResponse(
        success=len(failed_archive_ids) == 0,
        message=f"批量预处理完成，成功 {processed_count} 个文件",
        processed_count=processed_count,
        failed_count=len(failed_archive_ids),
        failed_archive_ids=failed_archive_ids,
    )


# ============================================================================
# 档案文件 (Archive File) 路由
# ============================================================================

@router.get("/{archive_id}/files", response_model=PaginatedArchiveFileResponse)
async def list_archive_files(
    session: SessionDep,
    archive_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
) -> PaginatedArchiveFileResponse:
    """获取档案的所有文件（分页）"""
    skip = (page - 1) * page_size
    files, total = archive_crud.get_archive_files(
        session=session, archive_id=archive_id, skip=skip, limit=page_size
    )
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0
    return PaginatedArchiveFileResponse(
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        items=[ArchiveFileResponse.model_validate(f) for f in files],
    )


@router.get("/files/{file_id}", response_model=ArchiveFileResponse)
async def get_archive_file(
    session: SessionDep,
    file_id: int,
) -> ArchiveFileResponse:
    """获取文件详情"""
    file = archive_crud.get_archive_file(session=session, file_id=file_id)
    if not file:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文件不存在")
    return ArchiveFileResponse.model_validate(file)


@router.get("/files/{file_id}/preview")
async def preview_archive_file(
    session: SessionDep,
    file_id: int,
):
    """预览档案文件（返回图片/ PDF）"""
    file = archive_crud.get_archive_file(session=session, file_id=file_id)
    if not file:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文件不存在")

    if not file.file_path:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文件路径不存在")

    # 根据存储位置获取文件内容
    if file.storage_location == "local":
        # 本地文件直接读取
        try:
            with open(file.file_path, "rb") as f:
                content = f.read()
        except FileNotFoundError:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文件不存在")
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"读取文件失败: {str(e)}")
    else:
        # MinIO/OSS 从对象存储下载
        content = storage_manager.download_file(object_key=file.file_path)

    # 根据文件类型设置 Content-Type
    # 优先使用 file_path 的扩展名（预处理后可能是 .jpg），否则用 file_type
    actual_ext = (file.file_path.rsplit(".", 1)[-1].lower() if "." in (file.file_path or "") else "")
    content_type_map = {
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "png": "image/png",
        "pdf": "application/pdf",
    }
    content_type = content_type_map.get(actual_ext or file.file_type or "", "application/octet-stream")

    # 构建 CSP header，允许同源 iframe 预览 PDF
    # frame-ancestors 控制谁能在 iframe/embed/object 中嵌套此资源
    csp = "frame-ancestors 'self'"

    # 安全的文件名（只保留ASCII字符）
    safe_filename = "".join(c if c.isascii() else "_" for c in file.file_name)

    return Response(
        content=content,
        media_type=content_type,
        headers={
            "Content-Disposition": f'inline; filename="{safe_filename}"',
            "Cache-Control": "public, max-age=3600",
            "Content-Security-Policy": csp,
        },
    )


@router.get("/files/{file_id}/download")
async def download_archive_file(
    session: SessionDep,
    file_id: int,
):
    """下载档案文件（返回文件流）"""
    file = archive_crud.get_archive_file(session=session, file_id=file_id)
    if not file:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文件不存在")

    if not file.file_path:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文件路径不存在")

    # 从 MinIO 下载文件
    content = storage_manager.download_file(object_key=file.file_path)

    # 根据文件类型设置 Content-Type
    content_type_map = {
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "png": "image/png",
        "pdf": "application/pdf",
    }
    content_type = content_type_map.get(file.file_type or "", "application/octet-stream")

    # 安全的文件名（只保留ASCII字符）
    safe_filename = "".join(c if c.isascii() else "_" for c in file.file_name)

    return Response(
        content=content,
        media_type=content_type,
        headers={
            "Content-Disposition": f'attachment; filename="{safe_filename}"',
            "Cache-Control": "no-cache",
        },
    )


# ============================================================================
# 文件上传 (Upload) 路由
# ============================================================================

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".pdf"}
MAX_FILE_SIZE = 20 * 1024 * 1024  # 20MB


@router.post("/upload", response_model=ArchiveFileUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_archive_file(
    session: SessionDep,
    archive_id: int = Query(..., description="档案ID"),
    file: UploadFile = File(..., description="上传的文件"),
) -> ArchiveFileUploadResponse:
    """
    上传档案文件

    - 支持格式: JPG, PNG, PDF
    - 最大文件大小: 20MB
    """
    # 验证档案存在
    archive = archive_crud.get_archive(session=session, archive_id=archive_id)
    if not archive:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="档案不存在")

    # 验证文件类型
    filename = file.filename or ""
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的文件类型，仅支持: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    # 读取文件内容
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"文件大小超过限制，最大 {MAX_FILE_SIZE // (1024 * 1024)}MB",
        )

    # 获取已存在的文件数量，用于确定页码
    existing_files, _ = archive_crud.get_archive_files(session=session, archive_id=archive_id)
    page_number = len(existing_files) + 1

    # 上传到 MinIO
    file_uuid = str(uuid.uuid4())
    content_type = file.content_type or "application/octet-stream"
    file_path = storage_manager.upload_bytes(
        data=content,
        filename=filename,
        content_type=content_type,
        folder=f"archives/{archive_id}",
    )

    # 创建文件记录
    file_record = archive_crud.create_archive_file(
        session=session,
        file_in={
            "archive_id": archive_id,
            "file_uuid": file_uuid,
            "file_name": filename,
            "file_path": file_path,
            "file_size": len(content),
            "file_type": ext.lstrip("."),
            "page_number": page_number,
            "is_preprocessed": False,
            "storage_location": "minio",
        },
    )

    # 更新档案的页数和文件状态
    archive_crud.update_archive(
        session=session,
        archive=archive,
        archive_in={
            "page_count": len(existing_files) + 1,
            "has_file": True,
            "file_status": ArchiveFileStatus.COMPLETED,
        },
    )

    return ArchiveFileUploadResponse(
        file_uuid=file_uuid,
        file_path=file_path,
        file_size=len(content),
        file_type=ext.lstrip("."),
        storage_location="minio",
    )


# ============================================================================
# 外部数据源预览与导入路由
# ============================================================================

def _get_data_source_config(session: Session, data_source_id: int) -> dict:
    """获取数据源配置"""
    # 首先从 archive-api 的 bdc_data_source 表查询
    from sqlmodel import select
    from app.systems.data_governance.archive.models import DataSource as ArchiveDataSource

    statement = select(ArchiveDataSource).where(ArchiveDataSource.id == data_source_id)
    ds = session.exec(statement).first()
    if ds:
        return ds.model_dump()

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"数据源 {data_source_id} 不存在"
    )


@router.post("/batches/preview", response_model=DataSourcePreviewResponse)
async def preview_external_datasource(
    session: SessionDep,
    request: DataSourcePreviewRequest,
) -> DataSourcePreviewResponse:
    """
    预览外部数据源查询结果

    - 解析 SQL 中的别名映射
    - 自动注入 division_id 过滤条件
    - 执行预览查询（限制10条）和计数查询
    """
    # 获取数据源配置
    try:
        ds_config = _get_data_source_config(session, request.data_source_id)
    except HTTPException:
        return DataSourcePreviewResponse(
            success=False,
            message="数据源不存在",
            sample_data=[],
            total_count=0,
            alias_mapping={},
            missing_required=["business_id", "datasource", "division_id", "business_type"],
        )

    # 解析 SQL 别名
    aliases = external_db_manager.parse_sql_aliases(request.sql_content)
    missing_required = external_db_manager.validate_required_aliases(aliases)

    if missing_required:
        return DataSourcePreviewResponse(
            success=False,
            message=f"缺少必需别名: {', '.join(missing_required)}",
            sample_data=[],
            total_count=0,
            alias_mapping=aliases,
            missing_required=missing_required,
        )

    # 注入 division_id 过滤
    modified_sql = external_db_manager.inject_division_filter(
        request.sql_content,
        request.division_id,
        "division_id"
    )

    # 构建预览 SQL（带 LIMIT）
    preview_sql = f"SELECT * FROM ({modified_sql}) AS t LIMIT 10"

    # 构建计数 SQL
    count_sql = f"SELECT COUNT(*) AS total FROM ({modified_sql}) AS t"

    try:
        # 获取数据库引擎
        engine = external_db_manager.get_engine(ds_config)
        params = {"current_division_id": request.division_id}

        # 执行预览查询
        sample_data = external_db_manager.execute_query(engine, preview_sql, params)

        # 执行计数查询
        count_result = external_db_manager.execute_query(engine, count_sql, params)
        total_count = count_result[0].get("total", 0) if count_result else 0

        return DataSourcePreviewResponse(
            success=True,
            message="预览成功",
            sample_data=sample_data,
            total_count=total_count,
            alias_mapping=aliases,
            missing_required=[],
        )
    except Exception as e:
        return DataSourcePreviewResponse(
            success=False,
            message=f"查询失败: {str(e)}",
            sample_data=[],
            total_count=0,
            alias_mapping=aliases,
            missing_required=missing_required,
        )


@router.post("/batches/{batch_id}/import", response_model=BatchImportResponse)
async def import_from_external_datasource(
    session: SessionDep,
    batch_id: int,
    request: DataSourceImportRequest,
) -> BatchImportResponse:
    """
    从外部数据源导入业务数据到 bdc_business_source 表

    - 验证 SQL 别名（必需: business_id, datasource, division_id, business_type）
    - 自动注入 division_id 过滤
    - 执行完整查询并插入 bdc_business_source 表
    - 系统自动填充: batch_id, is_archive_gen=false, source_data, created_at/updated_at
    """
    # 获取批次信息
    batch = archive_crud.get_archive_batch(session=session, batch_id=batch_id)
    if not batch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="批次不存在")

    # 获取数据源配置
    try:
        ds_config = _get_data_source_config(session, request.data_source_id)
    except HTTPException:
        return BatchImportResponse(
            success=False,
            message="数据源不存在",
            imported_count=0,
            failed_count=0,
            failed_business_ids=[],
        )

    # 解析 SQL 别名
    aliases = external_db_manager.parse_sql_aliases(request.sql_content)
    missing_required = external_db_manager.validate_required_aliases(aliases)

    if missing_required:
        return BatchImportResponse(
            success=False,
            message=f"缺少必需别名: {', '.join(missing_required)}",
            imported_count=0,
            failed_count=0,
            failed_business_ids=[],
        )

    # 注入 division_id 过滤
    modified_sql = external_db_manager.inject_division_filter(
        request.sql_content,
        request.division_id,
        "division_id"
    )

    try:
        # 获取数据库引擎
        engine = external_db_manager.get_engine(ds_config)
        params = {"current_division_id": request.division_id}

        # 执行完整查询
        rows = external_db_manager.execute_query(engine, modified_sql, params)

        imported_count = 0
        failed_count = 0
        failed_business_ids = []

        # 字段别名到 BusinessSource 字段的映射
        # 必需: business_id, datasource, division_id, business_type
        # 可选: dyid, maintype_id, maintype_name, subtype_id, subtype_name
        field_mapping = {
            "business_id": "business_id",
            "datasource": "datasource",
            "division_id": "division_id",
            "business_type": "business_type",
            "dyid": "dyid",
            "maintype_id": "maintype_id",
            "maintype_name": "maintype_name",
            "subtype_id": "subtype_id",
            "subtype_name": "subtype_name",
        }

        for row in rows:
            try:
                # 构建业务来源记录
                source_data = dict(row)  # 保留原始数据
                source_in = {
                    "batch_id": batch_id,
                    "source_data": source_data,
                    "division_id": request.division_id,
                }

                # 映射字段
                for alias_key, target_field in field_mapping.items():
                    alias_lower = alias_key.lower()
                    if alias_lower in row:
                        source_in[target_field] = row[alias_lower]
                    elif alias_key in ["business_id", "datasource", "division_id", "business_type"]:
                        # 必需字段如果没有值，抛出错误
                        raise ValueError(f"必需字段 {alias_key} 值为空")

                # 设置默认值
                if "is_archive_gen" not in source_in:
                    source_in["is_archive_gen"] = False

                # 创建业务来源记录
                archive_crud.create_business_source(session=session, source_in=source_in)
                imported_count += 1

            except Exception as row_err:
                failed_count += 1
                biz_id = row.get("business_id", "unknown")
                failed_business_ids.append(str(biz_id))

        # 更新批次总数
        archive_crud.update_archive_batch(
            session=session,
            batch=batch,
            batch_in={"total_count": imported_count}
        )

        message = f"导入完成，成功 {imported_count} 条"
        if failed_count > 0:
            message += f"，失败 {failed_count} 条"

        return BatchImportResponse(
            success=failed_count == 0,
            message=message,
            imported_count=imported_count,
            failed_count=failed_count,
            failed_business_ids=failed_business_ids,
        )

    except Exception as e:
        return BatchImportResponse(
            success=False,
            message=f"导入失败: {str(e)}",
            imported_count=0,
            failed_count=0,
            failed_business_ids=[],
        )
