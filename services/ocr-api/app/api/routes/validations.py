"""
模板验证 API 路由
"""
import uuid
from datetime import datetime

from fastapi import APIRouter, HTTPException, status

from app import crud
from app.api.deps import DBSession
from app.core.config import settings
from app.core.mq import mq_producer
from app.models import (
    SatisfactionRating,
    SubtaskStatus,
    TaskStatus,
    TaskType,
)
from app.schemas import (
    MessageResponse,
    SatisfactionFeedbackCreate,
    TemplateValidationCreate,
    TemplateValidationResponse,
)

router = APIRouter(prefix="/dg/ocr/validations", tags=["Template Validations"])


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
    if not versions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="模板没有可用版本",
        )
    current_version = versions[0]

    # 创建验证记录
    validation_dict = {
        "template_id": validation_data.template_id,
        "archive_id": validation_data.archive_id,
        "status": "pending",
        "progress": 0,
    }
    validation = await crud.create_template_validation(session, validation_dict)

    # 创建关联的任务
    task_dict = {
        "task_type": TaskType.VALIDATION,
        "priority": "NORMAL",
        "template_id": validation_data.template_id,
        "description": f"模板验证 {validation.id}",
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

        # 构建 MQ 消息体
        payload = {
            "subtask_id": str(subtask.id),
            "task_id": str(task.id),
            "archive_id": str(validation_data.archive_id),
            "template_version_id": str(current_version.id),
            "archive_type": template.archive_type,
            "output_schema": current_version.output_schema,
            "system_prompt": current_version.system_prompt,
            "user_prompt": current_version.user_prompt,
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
    validation_id: uuid.UUID,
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
        ocr_result_json=validation.ocr_result_json,
        satisfaction_rating=validation.satisfaction_rating,
        satisfaction_feedback=validation.satisfaction_feedback,
        created_at=validation.created_at,
    )


@router.post("/{validation_id}/feedback", response_model=MessageResponse)
async def submit_feedback(
    session: DBSession,
    validation_id: uuid.UUID,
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
