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
    ArchiveResponse,
    ArchiveUpdateRequest,
    BatchDeleteRequest,
    BatchDeleteResponse,
    BatchDownloadRequest,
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
