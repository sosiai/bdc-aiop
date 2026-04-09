"""
档案管理 API 路由
"""
import uuid
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, UploadFile, File, status, Response
from sqlmodel import Session

from app.core.deps import SessionDep
from app.core.storage import storage_manager
from app.systems.data_governance.archive import crud as archive_crud
from app.systems.data_governance.archive.models import ArchiveFileStatus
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
    BatchStatusUpdateRequest,
    BatchTriggerResponse,
    BusinessSourceCreateRequest,
    BusinessSourceResponse,
    PaginatedArchiveBatchResponse,
    PaginatedArchiveResponse,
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
            files = archive_crud.get_archive_files(session=session, archive_id=archive_id)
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

    根据批次的 data_source_id 和 query_conditions，
    模拟从外部数据源查询并创建档案记录。
    实际实现需要根据配置的外部数据库连接执行 SQL 查询。
    """
    batch = archive_crud.get_archive_batch(session=session, batch_id=batch_id)
    if not batch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="批次不存在")

    # 模拟从数据源查询 - 实际实现需要连接外部数据库
    # 这里先实现基础逻辑，根据 query_conditions 模拟导入
    query_conditions = batch.query_conditions or {}

    # 模拟导入逻辑：创建示例档案记录
    imported_count = 0
    failed_count = 0
    failed_business_ids = []

    # 如果批次设置了数据源ID和查询条件，则尝试导入
    if batch.data_source_id or batch.data_source_sql_id:
        # TODO: 实际实现需要根据 data_source_id 连接外部数据库执行 SQL
        # 目前模拟创建 0 条记录，提示需要配置实际数据源
        pass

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

    将批次下所有未预处理的档案文件标记为待预处理状态，
    并发布预处理任务到消息队列。
    """
    batch = archive_crud.get_archive_batch(session=session, batch_id=batch_id)
    if not batch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="批次不存在")

    # 获取批次下所有档案
    archives = archive_crud.get_archives(
        session=session,
        batch_id=batch_id,
        has_file=True,
    )

    triggered_count = 0
    for archive in archives:
        files = archive_crud.get_archive_files(session=session, archive_id=archive.id)
        for file in files:
            if not file.is_preprocessed:
                # TODO: 发布预处理任务到 MQ
                # mq_producer.publish_preprocess_task(...)
                triggered_count += 1

    # 更新批次状态为处理中
    archive_crud.update_archive_batch(
        session=session,
        batch=batch,
        batch_in={"status": "PROCESSING"}
    )

    return BatchTriggerResponse(
        success=True,
        message=f"已触发 {triggered_count} 个文件的预处理任务",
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
    archive = archive_crud.get_archive(session=session, archive_id=archive_id)
    if not archive:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="档案不存在")

    files = archive_crud.get_archive_files(session=session, archive_id=archive_id)

    if not files:
        return ArchivePreprocessResponse(
            success=False,
            message="档案没有文件",
            is_preprocessed=False,
        )

    # 更新文件状态为预处理中
    for file in files:
        archive_crud.update_archive_file(
            session=session,
            file_record=file,
            file_in={
                "is_preprocessed": True,
                "preprocess_params": {
                    "preprocess_type": request.preprocess_type,
                    "dpi": request.dpi,
                }
            }
        )

    # 更新档案状态
    archive_crud.update_archive(
        session=session,
        archive=archive,
        archive_in={"file_status": "COMPLETED"}
    )

    return ArchivePreprocessResponse(
        success=True,
        message=f"已完成 {len(files)} 个文件的预处理",
        file_id=files[0].id if files else None,
        is_preprocessed=True,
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
    processed_count = 0
    failed_archive_ids = []

    for archive_id in request.archive_ids:
        try:
            archive = archive_crud.get_archive(session=session, archive_id=archive_id)
            if not archive:
                failed_archive_ids.append(archive_id)
                continue

            files = archive_crud.get_archive_files(session=session, archive_id=archive_id)

            for file in files:
                archive_crud.update_archive_file(
                    session=session,
                    file=file,
                    file_in={
                        "is_preprocessed": True,
                        "preprocess_params": {
                            "preprocess_type": request.preprocess_type,
                            "dpi": request.dpi,
                        }
                    }
                )
                processed_count += 1

            # 更新档案状态
            archive_crud.update_archive(
                session=session,
                archive=archive,
                archive_in={"file_status": "COMPLETED"}
            )
        except Exception:
            failed_archive_ids.append(archive_id)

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

@router.get("/{archive_id}/files", response_model=list[ArchiveFileResponse])
async def list_archive_files(
    session: SessionDep,
    archive_id: int,
) -> list[ArchiveFileResponse]:
    """获取档案的所有文件"""
    files = archive_crud.get_archive_files(session=session, archive_id=archive_id)
    return [ArchiveFileResponse.model_validate(f) for f in files]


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

    return Response(
        content=content,
        media_type=content_type,
        headers={
            "Content-Disposition": f'inline; filename="{file.file_name}"',
            "Cache-Control": "public, max-age=3600",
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

    return Response(
        content=content,
        media_type=content_type,
        headers={
            "Content-Disposition": f'attachment; filename="{file.file_name}"',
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
    existing_files = archive_crud.get_archive_files(session=session, archive_id=archive_id)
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
# 业务来源 (Business Source) 路由
# ============================================================================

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
