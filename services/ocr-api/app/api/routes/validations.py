"""
模板验证 API 路由
"""
from datetime import datetime

from fastapi import APIRouter, HTTPException, status
from sqlmodel import select as model_select

from app import crud
from app.api.deps import DBSession, CurrentUserInfo
from app.core.config import settings, get_ocr_processing_config
from app.core.mq import mq_producer
from app.core.interface_config_client import get_ocr_flow_config
from app.models import (
    OcrSubtask,
    SatisfactionRating,
    SubtaskStatus,
    TaskStatus,
    TaskType,
)
from app.schemas import (
    BatchConflictResolveRequest,
    ConflictResolveRequest,
    MessageResponse,
    OcrResultResponse,
    OcrSubtaskResponse,
    OcrTaskDetailResponse,
    PaginatedResponse,
    SatisfactionFeedbackCreate,
    TemplateValidationCreate,
    TemplateValidationResponse,
    ValidationResultResponse,
)

router = APIRouter(prefix="/dg/ocr/validations", tags=["Template Validations"])


def _ensure_division_access(
    requested_division_id: int | None,
    division_ids: list[int] | None,
) -> None:
    if requested_division_id is None or division_ids is None:
        return
    if requested_division_id not in division_ids:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问该区县数据",
        )


@router.get("", response_model=PaginatedResponse)
async def list_validations(
    session: DBSession,
    user_info: CurrentUserInfo,
    page: int = 1,
    page_size: int = 20,
    template_id: int | None = None,
    status: str | None = None,
    division_id: int | None = None,
) -> PaginatedResponse:
    """
    获取模板验证列表

    - **page**: 页码 (默认 1)
    - **page_size**: 每页数量 (默认 20)
    - **template_id**: 按模板ID筛选
    - **status**: 按状态筛选 (pending/processing/success/failed)
    - **division_id**: 区县ID
    """
    skip = (page - 1) * page_size
    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)

    validations, total = await crud.get_template_validations(
        session,
        skip=skip,
        limit=page_size,
        template_id=template_id,
        status=status,
        division_ids=[division_id] if division_id is not None else division_ids,
    )

    return PaginatedResponse(
        success=True,
        data=[
            TemplateValidationResponse(
                id=v.id,
                template_id=v.template_id,
                archive_id=v.archive_id,
                task_id=v.task_id,
                status=v.status,
                progress=v.progress,
                division_id=v.division_id,
                ocr_result_json=v.ocr_result_json,
                satisfaction_rating=v.satisfaction_rating,
                satisfaction_feedback=v.satisfaction_feedback,
                validated_by=v.validated_by,
                created_at=v.created_at,
                updated_at=v.updated_at,
            ).model_dump()
            for v in validations
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if total > 0 else 0,
    )


@router.post("", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def create_validation(
    session: DBSession,
    validation_data: TemplateValidationCreate,
    user_info: CurrentUserInfo,
    division_id: int | None = None,
) -> MessageResponse:
    """
    创建模板验证

    - **template_id**: 模板ID
    - **archive_id**: 档案ID (可选，如果不提供则使用上传的文件)
    - **uploaded_files**: 上传的文件内容 (可选)
    - **division_id**: 区县ID
    """
    division_ids = user_info.get("division_ids")
    # 验证模板存在
    template = await crud.get_template(session, validation_data.template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )

    requested_division_id = division_id if division_id is not None else validation_data.division_id
    _ensure_division_access(requested_division_id, division_ids)

    # 获取最新版本
    versions = await crud.get_template_versions(session, validation_data.template_id)

    # 如果没有版本，自动创建一个默认版本
    if not versions:
        from app.models import TemplateVersion
        new_version = TemplateVersion(
            template_id=validation_data.template_id,
            version="1.0.0",
            change_type="minor",
            change_description="自动创建初始版本",
            is_active=True,
            system_prompt=template.system_prompt or "",
            user_prompt=template.user_prompt or "",
            output_schema=template.output_schema or {},
            division_id=template.division_id if template.division_id is not None else 0,
        )
        session.add(new_version)
        await session.flush()
        current_version = new_version
    else:
        current_version = versions[0]

    archive_division_id: int | None = None
    if validation_data.archive_id:
        from app.core.archive_client import archive_client

        archive = await archive_client.get_archive(validation_data.archive_id)
        if archive:
            archive_division_id = archive.get("division_id")

    if (
        requested_division_id is not None
        and template.division_id is not None
        and template.division_id != requested_division_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问该区县数据",
        )
    if (
        requested_division_id is not None
        and archive_division_id is not None
        and archive_division_id != requested_division_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问该区县数据",
        )

    # 确保 division_id 不为 None（数据库 bdc_ocr_task.division_id 有 NOT NULL 约束）
    task_division_id = (
        requested_division_id
        if requested_division_id is not None
        else archive_division_id
        if archive_division_id is not None
        else template.division_id
        if template.division_id is not None
        else 0
    )

    # 创建验证记录
    validation_dict = {
        "template_id": validation_data.template_id,
        "archive_id": validation_data.archive_id,
        "status": "pending",
        "progress": 0,
        "division_id": task_division_id,
    }
    validation = await crud.create_template_validation(session, validation_dict)

    # 创建关联的任务
    task_dict = {
        "task_type": TaskType.VALIDATION,
        "priority": "NORMAL",
        "template_id": validation_data.template_id,
        "description": f"模板验证 {validation.id}",
        "division_id": task_division_id,
        "status": TaskStatus.PENDING,
        "total_count": 1,
    }
    task = await crud.create_ocr_task(session, task_dict)

    # 更新验证记录的任务ID
    validation.task_id = task.id

    # 如果有档案ID，创建子任务并发送 MQ 消息
    if validation_data.archive_id:
        queue_name = settings.OCR_QUEUE_NORMAL

        subtask_dict = {
            "task_id": task.id,
            "archive_id": validation_data.archive_id,
            "template_version_id": current_version.id,
            "status": SubtaskStatus.PENDING,
            "queue_name": queue_name,
        }
        subtask = await crud.create_ocr_subtask(session, subtask_dict)

        # 获取档案信息
        archive_division_for_payload = archive_division_id if archive_division_id is not None else task_division_id

        # 获取文件路径
        files = await archive_client.get_archive_files(validation_data.archive_id)
        file_paths = [f["file_path"] for f in files if f.get("file_path")]

        # 获取 OCR Flow 配置（仅当 model_provider=internal 时使用）
        ocr_flow_config = None
        model_provider_str = template.model_provider.value
        if model_provider_str == "internal":
            ocr_flow_config = await get_ocr_flow_config(session)
            if not ocr_flow_config:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"未找到 OCR Flow 接口配置，请检查 bdc_interface_config 表",
                )

        # 构建 MQ 消息体 - 根据 model_provider 选择配置
        payload = {
            "task_id": str(task.id),
            "subtask_id": str(subtask.id),
            "division_id": archive_division_for_payload,
            "archive_id": str(validation_data.archive_id),
            "archive_type": template.archive_type,
            "imgno": validation_data.archive_id,
            "img_type": template.archive_type,
            "file_paths": file_paths,
            "model_provider": model_provider_str,
            # Ollama 配置（model_provider=ollama 时使用）
            "ollama_config": {
                "model_name": template.model_name,
                "system_prompt": current_version.system_prompt or "",
                "user_prompt": current_version.user_prompt or "",
                "timeout": 120,
            },
            # OCR Flow 配置（model_provider=internal 时使用，从 interface_config 获取）
            "ocr_flow_config": ocr_flow_config,
            "output_schema": current_version.output_schema,
            "ocr_processing_config": get_ocr_processing_config(template.archive_type),
        }

        # 测绘院大模型配置（model_provider=ceyuan 时使用，需要 workflow_id）
        if model_provider_str == "ceyuan":
            if not template.workflow_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"选择测绘院大模型时必须配置 workflow_id（流程ID）",
                )
            payload["ceyuan_config"] = {
                "workflow_id": template.workflow_id,
                "model_name": template.model_name,
                "system_prompt": current_version.system_prompt or "",
                "user_prompt": current_version.user_prompt or "",
            }

        message_id = await mq_producer.publish_task(
            queue_name=queue_name,
            payload=payload,
            priority="NORMAL",
        )

        subtask.message_id = message_id

    task.started_at = datetime.utcnow()

    # 显式提交事务
    await session.commit()

    return MessageResponse(
        success=True,
        message="验证任务已创建",
        data={
            "validation_id": str(validation.id),
            "task_id": str(task.id),
        },
    )


@router.get("/{validation_id}", response_model=TemplateValidationResponse)
async def get_validation(
    session: DBSession,
    validation_id: int,
    user_info: CurrentUserInfo,
    division_id: int | None = None,
) -> TemplateValidationResponse:
    """
    获取验证状态和结果

    - **validation_id**: 验证记录ID
    """
    validation = await crud.get_template_validation(session, validation_id)
    if not validation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="验证记录不存在",
        )

    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)
    effective_divisions = [division_id] if division_id is not None else division_ids
    if (
        effective_divisions is not None
        and validation.division_id is not None
        and validation.division_id not in effective_divisions
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问该区县数据",
        )

    return TemplateValidationResponse(
        id=validation.id,
        template_id=validation.template_id,
        archive_id=validation.archive_id,
        task_id=validation.task_id,
        status=validation.status,
        progress=validation.progress,
        division_id=validation.division_id,
        ocr_result_json=validation.ocr_result_json,
        satisfaction_rating=validation.satisfaction_rating,
        satisfaction_feedback=validation.satisfaction_feedback,
        validated_by=validation.validated_by,
        created_at=validation.created_at,
        updated_at=validation.updated_at,
    )


@router.get("/{validation_id}/results", response_model=ValidationResultResponse)
async def get_validation_results(
    session: DBSession,
    validation_id: int,
    user_info: CurrentUserInfo,
    division_id: int | None = None,
) -> ValidationResultResponse:
    """
    获取验证结果详情

    - **validation_id**: 验证记录ID
    返回验证记录、关联任务、子任务状态及字段识别结果
    """
    validation, subtasks, results = await crud.get_validation_with_results(
        session, validation_id
    )

    if not validation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="验证记录不存在",
        )

    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)
    effective_divisions = [division_id] if division_id is not None else division_ids
    if (
        effective_divisions is not None
        and validation.division_id is not None
        and validation.division_id not in effective_divisions
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问该区县数据",
        )

    # 获取关联任务详情
    task = await crud.get_ocr_task(session, validation.task_id) if validation.task_id else None

    return ValidationResultResponse(
        validation=TemplateValidationResponse(
            id=validation.id,
            template_id=validation.template_id,
            archive_id=validation.archive_id,
            task_id=validation.task_id,
            status=validation.status,
            progress=validation.progress,
            division_id=validation.division_id,
            ocr_result_json=validation.ocr_result_json,
            satisfaction_rating=validation.satisfaction_rating,
            satisfaction_feedback=validation.satisfaction_feedback,
            validated_by=validation.validated_by,
            created_at=validation.created_at,
            updated_at=validation.updated_at,
        ),
        task=OcrTaskDetailResponse(
            id=task.id,
            task_no=task.task_no,
            task_type=task.task_type,
            priority=task.priority,
            status=task.status,
            template_id=task.template_id,
            batch_id=task.batch_id,
            total_count=task.total_count,
            completed_count=task.completed_count,
            failed_count=task.failed_count,
            progress=task.progress,
            description=task.description,
            division_id=task.division_id,
            created_by=task.created_by,
            created_at=task.created_at,
            started_at=task.started_at,
            completed_at=task.completed_at,
            subtasks=[
                OcrSubtaskResponse(
                    id=s.id,
                    task_id=s.task_id,
                    subtask_no=s.subtask_no,
                    business_id=s.business_id,
                    archive_id=s.archive_id,
                    archive_type=s.archive_type,
                    division_id=s.division_id,
                    template_version_id=s.template_version_id,
                    status=s.status,
                    retry_count=s.retry_count,
                    error_message=s.error_message,
                    queue_name=s.queue_name,
                    message_id=s.message_id,
                    processing_time_ms=s.processing_time_ms,
                    created_at=s.created_at,
                    started_at=s.started_at,
                    completed_at=s.completed_at,
                )
                for s in subtasks
            ],
        ) if task else OcrTaskDetailResponse(
            id=0,
            task_no=None,
            task_type=TaskType.BATCH,
            priority="NORMAL",
            status=TaskStatus.PENDING,
            template_id=None,
            batch_id=None,
            total_count=0,
            completed_count=0,
            failed_count=0,
            progress=0.0,
            description=None,
            division_id=None,
            created_by=None,
            created_at=datetime.utcnow(),
            started_at=None,
            completed_at=None,
            subtasks=[],
        ),
        subtask_results=[
            OcrSubtaskResponse(
                id=s.id,
                task_id=s.task_id,
                subtask_no=s.subtask_no,
                business_id=s.business_id,
                archive_id=s.archive_id,
                archive_type=s.archive_type,
                division_id=s.division_id,
                template_version_id=s.template_version_id,
                status=s.status,
                retry_count=s.retry_count,
                error_message=s.error_message,
                queue_name=s.queue_name,
                message_id=s.message_id,
                processing_time_ms=s.processing_time_ms,
                created_at=s.created_at,
                started_at=s.started_at,
                completed_at=s.completed_at,
            )
            for s in subtasks
        ],
        field_results=[
            OcrResultResponse(
                id=r.id,
                subtask_id=r.subtask_id,
                business_id=r.business_id,
                business_type=r.business_type,
                division_id=r.division_id,
                archive_id=r.archive_id,
                archive_type=r.archive_type,
                archive_file_uuids=r.archive_file_uuids,
                archive_code=r.archive_code,
                ocr_template_id=r.ocr_template_id,
                ocr_result_json=r.ocr_result_json,
                parse_status=r.parse_status,
                parse_error=r.parse_error,
                audit_status=r.audit_status,
                audit_type=r.audit_type,
                audit_rule=r.audit_rule,
                audited_by=r.audited_by,
                audited_at=r.audited_at,
                audit_comment=r.audit_comment,
                is_synced=r.is_synced,
                synced_at=r.synced_at,
                sync_fail_reason=r.sync_fail_reason,
            )
            for r in results
        ],
    )


@router.post("/{validation_id}/feedback", response_model=MessageResponse)
async def submit_feedback(
    session: DBSession,
    validation_id: int,
    feedback: SatisfactionFeedbackCreate,
    user_info: CurrentUserInfo,
    division_id: int | None = None,
) -> MessageResponse:
    """
    提交满意度反馈

    - **validation_id**: 验证记录ID
    - **satisfaction_rating**: 满意度 (satisfied/neutral/unsatisfied)
    - **satisfaction_feedback**: 反馈意见
    """
    validation = await crud.update_validation_satisfaction(
        session,
        validation_id,
        rating=feedback.satisfaction_rating.value,
        feedback=feedback.satisfaction_feedback,
        validated_by=feedback.validated_by,
    )

    if not validation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="验证记录不存在",
        )

    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)
    effective_divisions = [division_id] if division_id is not None else division_ids
    if (
        effective_divisions is not None
        and validation.division_id is not None
        and validation.division_id not in effective_divisions
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问该区县数据",
        )

    return MessageResponse(
        success=True,
        message="反馈已提交",
    )


@router.get("/{validation_id}/conflicts", response_model=PaginatedResponse)
async def list_validation_conflicts(
    session: DBSession,
    validation_id: int,
    user_info: CurrentUserInfo,
    page: int = 1,
    page_size: int = 20,
    division_id: int | None = None,
) -> PaginatedResponse:
    """
    获取验证记录的字段冲突列表

    - **validation_id**: 验证记录ID
    - **page**: 页码 (默认 1)
    - **page_size**: 每页数量 (默认 20)
    """
    # 验证记录存在
    validation = await crud.get_template_validation(session, validation_id)
    if not validation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="验证记录不存在",
        )

    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)
    effective_divisions = [division_id] if division_id is not None else division_ids
    if (
        effective_divisions is not None
        and validation.division_id is not None
        and validation.division_id not in effective_divisions
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问该区县数据",
        )

    # 获取关联的子任务
    task = await crud.get_ocr_task(session, validation.task_id) if validation.task_id else None
    if not task:
        return PaginatedResponse(
            success=True, data=[], total=0, page=page, page_size=page_size, total_pages=0
        )

    subtasks_result = await session.execute(
        model_select(OcrSubtask).where(
            OcrSubtask.task_id == task.id,
            OcrSubtask.is_deleted == False,
        )
    )
    subtask_ids = [s.id for s in subtasks_result.scalars().all()]

    # 获取冲突
    conflicts = await crud.get_conflicts_by_validation(session, validation_id, subtask_ids)
    total = len(conflicts)
    skip = (page - 1) * page_size
    paginated_conflicts = conflicts[skip : skip + page_size]

    return PaginatedResponse(
        success=True,
        data=[
            {
                "id": c.id,
                "subtask_id": c.subtask_id,
                "field_name": c.field_name,
                "conflict_values": c.conflict_values,
                "resolved_value": c.selected_value,
                "resolution": c.select_reason,
                "created_at": c.created_at,
                "updated_at": c.updated_at,
            }
            for c in paginated_conflicts
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if total > 0 else 0,
    )


@router.post("/{validation_id}/conflicts/{conflict_id}/resolve", response_model=MessageResponse)
async def resolve_validation_conflict(
    session: DBSession,
    validation_id: int,
    conflict_id: int,
    resolve_data: ConflictResolveRequest,
) -> MessageResponse:
    """
    解决单个字段冲突

    - **validation_id**: 验证记录ID
    - **conflict_id**: 冲突ID
    - **resolved_value**: 解决后的值
    - **resolution**: 解决方式 (manual/auto)
    """
    conflict = await crud.resolve_conflict(
        session,
        conflict_id=conflict_id,
        resolved_value=resolve_data.resolved_value,
        resolution=resolve_data.resolution,
    )

    if not conflict:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="冲突记录不存在",
        )

    return MessageResponse(
        success=True,
        message="冲突已解决",
    )


@router.post("/{validation_id}/conflicts/batch-resolve", response_model=MessageResponse)
async def batch_resolve_validation_conflicts(
    session: DBSession,
    validation_id: int,
    resolve_data: BatchConflictResolveRequest,
) -> MessageResponse:
    """
    批量解决字段冲突

    - **validation_id**: 验证记录ID
    - **conflicts**: 冲突解决列表，每项包含 conflict_id, resolved_value, resolution
    """
    # 验证记录存在
    validation = await crud.get_template_validation(session, validation_id)
    if not validation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="验证记录不存在",
        )

    conflict_updates = [
        {"conflict_id": c.conflict_id, "resolved_value": c.resolved_value, "resolution": c.resolution}
        for c in resolve_data.conflicts
    ]
    resolved = await crud.batch_resolve_conflicts(session, conflict_updates)

    return MessageResponse(
        success=True,
        message=f"已解决 {len(resolved)} 个冲突",
    )


# ===== 字段映射引擎相关路由 =====


@router.post("/{validation_id}/parse-and-merge", response_model=MessageResponse)
async def parse_and_merge_validation_result(
    session: DBSession,
    validation_id: int,
    ocr_json: dict,
) -> MessageResponse:
    """
    解析 OCR JSON 并按优先级合并为业务字段

    - **validation_id**: 验证记录ID
    - **ocr_json**: OCR 返回的原始 JSON
    """
    validation = await crud.get_template_validation(session, validation_id)
    if not validation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="验证记录不存在",
        )

    # 获取关联的 OCR 结果
    task = await crud.get_ocr_task(session, validation.task_id) if validation.task_id else None
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="验证任务不存在",
        )

    # 获取子任务
    subtasks_result = await session.execute(
        model_select(OcrSubtask).where(
            OcrSubtask.task_id == task.id,
            OcrSubtask.is_deleted == False,
        )
    )
    subtasks = list(subtasks_result.scalars().all())
    if not subtasks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="子任务不存在",
        )

    # 获取 OCR 结果
    from app.models import OcrResult
    results_result = await session.execute(
        model_select(OcrResult).where(OcrResult.subtask_id == subtasks[0].id)
    )
    ocr_result = results_result.scalar_one_or_none()
    if not ocr_result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="OCR 结果不存在",
        )

    # 解析并合并字段
    fields, unions = await crud.parse_and_merge_ocr_result(
        session,
        ocr_result_id=ocr_result.id,
        ocr_json=ocr_json,
        template_id=validation.template_id,
    )

    return MessageResponse(
        success=True,
        message=f"已解析 {len(fields)} 个字段并合并为 {len(unions)} 个业务字段",
        data={
            "fields_count": len(fields),
            "unions_count": len(unions),
        },
    )


@router.get("/{validation_id}/fields", response_model=PaginatedResponse)
async def list_validation_fields(
    session: DBSession,
    validation_id: int,
    page: int = 1,
    page_size: int = 100,
) -> PaginatedResponse:
    """
    获取验证记录的字段列表

    - **validation_id**: 验证记录ID
    - **page**: 页码 (默认 1)
    - **page_size**: 每页数量 (默认 100)
    """
    validation = await crud.get_template_validation(session, validation_id)
    if not validation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="验证记录不存在",
        )

    # 获取 OCR 结果
    task = await crud.get_ocr_task(session, validation.task_id) if validation.task_id else None
    if not task:
        return PaginatedResponse(
            success=True, data=[], total=0, page=page, page_size=page_size, total_pages=0
        )

    subtasks_result = await session.execute(
        model_select(OcrSubtask).where(
            OcrSubtask.task_id == task.id,
            OcrSubtask.is_deleted == False,
        )
    )
    subtasks = list(subtasks_result.scalars().all())
    if not subtasks:
        return PaginatedResponse(
            success=True, data=[], total=0, page=page, page_size=page_size, total_pages=0
        )

    from app.models import OcrResult
    results_result = await session.execute(
        model_select(OcrResult).where(OcrResult.subtask_id == subtasks[0].id)
    )
    ocr_result = results_result.scalar_one_or_none()
    if not ocr_result:
        return PaginatedResponse(
            success=True, data=[], total=0, page=page, page_size=page_size, total_pages=0
        )

    # 获取字段
    fields = await crud.get_ocr_result_fields(session, ocr_result.id)
    total = len(fields)
    skip = (page - 1) * page_size
    paginated_fields = fields[skip : skip + page_size]

    from app.schemas import OcrResultFieldResponse
    return PaginatedResponse(
        success=True,
        data=[
            OcrResultFieldResponse(
                id=f.id,
                ocr_result_id=f.ocr_result_id,
                field_key=f.field_key,
                field_category=f.field_category,
                field_value=f.field_value,
                field_confidence=f.field_confidence,
                field_bbox=f.field_bbox,
                field_page=f.field_page,
                parent_key=f.parent_key,
                line_index=f.line_index,
                audit_status=f.audit_status,
                audit_decision=f.audit_decision,
                field_corrected_value=f.field_corrected_value,
                audited_by=f.audited_by,
                audited_at=f.audited_at,
                audit_comment=f.audit_comment,
                created_at=f.created_at,
            ).model_dump()
            for f in paginated_fields
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if total > 0 else 0,
    )


@router.get("/{validation_id}/unions", response_model=PaginatedResponse)
async def list_validation_unions(
    session: DBSession,
    validation_id: int,
    page: int = 1,
    page_size: int = 100,
) -> PaginatedResponse:
    """
    获取验证记录的合并字段列表

    - **validation_id**: 验证记录ID
    - **page**: 页码 (默认 1)
    - **page_size**: 每页数量 (默认 100)
    """
    validation = await crud.get_template_validation(session, validation_id)
    if not validation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="验证记录不存在",
        )

    # 获取 OCR 结果
    task = await crud.get_ocr_task(session, validation.task_id) if validation.task_id else None
    if not task:
        return PaginatedResponse(
            success=True, data=[], total=0, page=page, page_size=page_size, total_pages=0
        )

    subtasks_result = await session.execute(
        model_select(OcrSubtask).where(
            OcrSubtask.task_id == task.id,
            OcrSubtask.is_deleted == False,
        )
    )
    subtasks = list(subtasks_result.scalars().all())
    if not subtasks:
        return PaginatedResponse(
            success=True, data=[], total=0, page=page, page_size=page_size, total_pages=0
        )

    from app.models import OcrResult
    results_result = await session.execute(
        model_select(OcrResult).where(OcrResult.subtask_id == subtasks[0].id)
    )
    ocr_result = results_result.scalar_one_or_none()
    if not ocr_result:
        return PaginatedResponse(
            success=True, data=[], total=0, page=page, page_size=page_size, total_pages=0
        )

    # 获取合并字段
    unions = await crud.get_ocr_result_unions(session, ocr_result.id)
    total = len(unions)
    skip = (page - 1) * page_size
    paginated_unions = unions[skip : skip + page_size]

    from app.schemas import OcrResultUnionResponse
    return PaginatedResponse(
        success=True,
        data=[
            OcrResultUnionResponse(
                id=u.id,
                ocr_result_id=u.ocr_result_id,
                business_id=u.business_id,
                business_type=u.business_type,
                division_id=u.division_id,
                archive_id=u.archive_id,
                archive_type=u.archive_type,
                ocr_template_id=u.ocr_template_id,
                business_field_id=u.business_field_id,
                business_field_name=u.business_field_name,
                field_value=u.field_value,
                field_confidence=u.field_confidence,
                source_field_key=u.source_field_key,
                source_values=u.source_values,
                audit_status=u.audit_status,
                audited_by=u.audited_by,
                audited_at=u.audited_at,
                field_corrected_value=u.field_corrected_value,
                audit_comment=u.audit_comment,
                created_at=u.created_at,
            ).model_dump()
            for u in paginated_unions
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if total > 0 else 0,
    )
