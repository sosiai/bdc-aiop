"""
模板验证 API 路由
"""
from datetime import datetime

from fastapi import APIRouter, HTTPException, status
from sqlmodel import select as model_select

from app import crud
from app.api.deps import DBSession, CurrentUserInfo
from app.core.config import settings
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


@router.get("", response_model=PaginatedResponse)
async def list_validations(
    session: DBSession,
    user_info: CurrentUserInfo,
    page: int = 1,
    page_size: int = 20,
    template_id: int | None = None,
    status: str | None = None,
) -> PaginatedResponse:
    """
    获取模板验证列表

    - **page**: 页码 (默认 1)
    - **page_size**: 每页数量 (默认 20)
    - **template_id**: 按模板ID筛选
    - **status**: 按状态筛选 (pending/processing/success/failed)
    - **x_division_ids**: 用户可访问的区县ID列表（通过请求头传递）
    """
    skip = (page - 1) * page_size
    division_ids = user_info.get("division_ids")

    validations, total = await crud.get_template_validations(
        session,
        skip=skip,
        limit=page_size,
        template_id=template_id,
        status=status,
        division_ids=division_ids,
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
) -> MessageResponse:
    """
    创建模板验证

    - **template_id**: 模板ID
    - **archive_id**: 档案ID (可选，如果不提供则使用上传的文件)
    - **uploaded_files**: 上传的文件内容 (可选)
    """
    # 验证模板存在
    template = await crud.get_template(session, validation_data.template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )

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
        )
        session.add(new_version)
        await session.flush()
        current_version = new_version
    else:
        current_version = versions[0]

    # 创建验证记录
    validation_dict = {
        "template_id": validation_data.template_id,
        "archive_id": validation_data.archive_id,
        "status": "pending",
        "progress": 0,
        "division_id": validation_data.division_id or 0,
    }
    validation = await crud.create_template_validation(session, validation_dict)

    # 创建关联的任务
    task_dict = {
        "task_type": TaskType.VALIDATION,
        "priority": "NORMAL",
        "template_id": validation_data.template_id,
        "description": f"模板验证 {validation.id}",
        "division_id": validation_data.division_id,
        "status": TaskStatus.PENDING,
        "total_count": 1,
    }
    task = await crud.create_ocr_task(session, task_dict)

    # 更新验证记录的任务ID
    validation.task_id = task.id

    # 如果有档案ID，创建子任务并发送 MQ 消息
    if validation_data.archive_id:
        from app.core.archive_client import archive_client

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
        archive = await archive_client.get_archive(validation_data.archive_id)
        division_id = archive.get("division_id", 0) if archive else validation_data.division_id or 0

        # 获取文件路径
        files = await archive_client.get_archive_files(validation_data.archive_id)
        file_paths = [f["file_path"] for f in files if f.get("file_path")]

        # 获取 OCR Flow 配置（仅当 model_provider=internal 时使用）
        ocr_flow_config = None
        model_provider_str = str(template.model_provider).lower()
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
            "division_id": division_id,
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
                field_name=r.field_name,
                field_value=r.field_value,
                confidence=r.confidence,
                source_field_id=r.source_field_id,
            )
            for r in results
        ],
    )


@router.post("/{validation_id}/feedback", response_model=MessageResponse)
async def submit_feedback(
    session: DBSession,
    validation_id: int,
    feedback: SatisfactionFeedbackCreate,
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

    return MessageResponse(
        success=True,
        message="反馈已提交",
    )


@router.get("/{validation_id}/conflicts", response_model=PaginatedResponse)
async def list_validation_conflicts(
    session: DBSession,
    validation_id: int,
    page: int = 1,
    page_size: int = 20,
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
                "resolved_value": c.resolved_value,
                "resolution": c.resolution,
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
