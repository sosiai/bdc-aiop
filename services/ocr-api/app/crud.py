"""
OCR API CRUD Operations
"""
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select as model_select

from app.models import (
    OcrReturnField,
    OcrResult,
    OcrSubtask,
    OcrTask,
    OcrTemplate,
    OcrTemplateBase,
    FieldConflict,
    SubtaskStatus,
    TaskStatus,
    TemplateField,
    TemplateValidation,
    TemplateVersion,
    VersionChangeType,
)


def get_datetime_utc() -> datetime:
    """返回 UTC 时间（timezone-naive，用于数据库存储）"""
    return datetime.utcnow()


# ===== 模板 CRUD =====


async def create_template(
    session: AsyncSession,
    template_create: dict[str, Any],
) -> OcrTemplate:
    """创建 OCR 模板"""
    template = OcrTemplate(**template_create)
    session.add(template)
    await session.flush()

    # 如果提供了版本信息，创建初始版本
    if "version" in template_create and template_create["version"]:
        version_data = template_create["version"]
        version = TemplateVersion(
            template_id=template.id,
            version="1.0.0",
            change_type=version_data.get("change_type", VersionChangeType.MAJOR),
            change_description=version_data.get("change_description", "初始版本"),
            is_active=True,
            system_prompt=version_data.get("system_prompt"),
            user_prompt=version_data.get("user_prompt"),
            output_schema=version_data.get("output_schema"),
        )
        session.add(version)
        await session.flush()

        # 创建字段映射
        for field_data in version_data.get("fields", []):
            field = TemplateField(
                version_id=version.id,
                business_field_id=field_data["business_field_id"],
                business_field_name=field_data["business_field_name"],
                field_type=field_data["field_type"],
                field_priority=field_data.get("field_priority", 1),
                archive_type_priority=field_data.get("archive_type_priority", 1),
                description=field_data.get("description"),
                enum_values=field_data.get("enum_values"),
            )
            session.add(field)
            await session.flush()

            # 创建返回字段
            for rf_data in field_data.get("return_fields", []):
                rf = OcrReturnField(
                    template_field_id=field.id,
                    label=rf_data["label"],
                    json_key=rf_data["json_key"],
                    priority=rf_data.get("priority", 1),
                )
                session.add(rf)

    await session.refresh(template)
    return template


async def get_template(
    session: AsyncSession,
    template_id: int,
) -> OcrTemplate | None:
    """获取模板详情"""
    result = await session.execute(
        model_select(OcrTemplate).where(
            OcrTemplate.id == template_id,
            OcrTemplate.is_deleted == False,
        )
    )
    return result.scalar_one_or_none()


async def get_templates(
    session: AsyncSession,
    skip: int = 0,
    limit: int = 20,
    archive_type: str | None = None,
    status: str | None = None,
) -> tuple[list[OcrTemplate], int]:
    """获取模板列表"""
    query = model_select(OcrTemplate).where(OcrTemplate.is_deleted == False)

    if archive_type:
        query = query.where(OcrTemplate.archive_type == archive_type)
    if status:
        query = query.where(OcrTemplate.status == status)

    # 计数
    count_result = await session.execute(
        select(func.count()).select_from(query.subquery())
    )
    total = count_result.scalar() or 0

    # 分页
    query = query.offset(skip).limit(limit).order_by(OcrTemplate.created_at.desc())
    result = await session.execute(query)
    templates = result.scalars().all()

    return list(templates), total


async def update_template(
    session: AsyncSession,
    template_id: int,
    template_update: dict[str, Any],
) -> OcrTemplate | None:
    """更新模板"""
    template = await get_template(session, template_id)
    if not template:
        return None

    # 更新基础字段
    for key, value in template_update.items():
        if key not in ("version", "change_description") and value is not None:
            setattr(template, key, value)

    # 如果有变更描述，创建新版本
    if "change_description" in template_update and template_update["change_description"]:
        change_desc = template_update["change_description"]

        # 判断变更类型
        change_type = VersionChangeType.PATCH
        if "version" in template_update and template_update["version"]:
            version_data = template_update["version"]
            change_type = version_data.get("change_type", VersionChangeType.MINOR)

        # 获取当前正式版本的版本字符串
        result = await session.execute(
            model_select(TemplateVersion).where(
                TemplateVersion.template_id == template_id,
                TemplateVersion.is_active == True,
            ).order_by(TemplateVersion.created_at.desc())
        )
        current_version_str = result.scalars().first()

        # 解析当前版本字符串，默认为 "1.0.0"
        if current_version_str:
            try:
                parts = current_version_str.version.split(".")
                major = int(parts[0])
                minor = int(parts[1])
                patch = int(parts[2])
            except (AttributeError, IndexError, ValueError):
                major, minor, patch = 1, 0, 0
        else:
            major, minor, patch = 1, 0, 0

        # 根据变更类型更新版本号
        if change_type == VersionChangeType.MAJOR:
            major = template.current_version + 1
            minor, patch = 0, 0
        elif change_type == VersionChangeType.MINOR:
            minor += 1
            patch = 0
        else:  # PATCH
            patch += 1

        new_version_str = f"{major}.{minor}.{patch}"
        new_version_num = template.current_version + 1
        template.current_version = new_version_num

        version = TemplateVersion(
            template_id=template.id,
            version=new_version_str,
            change_type=change_type,
            change_description=change_desc,
            is_active=False,
            system_prompt=template_update.get("system_prompt"),
            user_prompt=template_update.get("user_prompt"),
            output_schema=template_update.get("output_schema"),
        )
        session.add(version)

    template.updated_at = get_datetime_utc()
    await session.flush()
    await session.refresh(template)
    return template


async def delete_template(
    session: AsyncSession,
    template_id: int,
) -> bool:
    """删除模板（软删除）"""
    template = await get_template(session, template_id)
    if not template:
        return False

    template.is_deleted = True
    template.deleted_at = get_datetime_utc()
    await session.flush()
    return True


async def publish_template(
    session: AsyncSession,
    template_id: int,
) -> OcrTemplate | None:
    """发布模板"""
    template = await get_template(session, template_id)
    if not template:
        return None

    # 找到当前版本并激活
    result = await session.execute(
        model_select(TemplateVersion).where(
            TemplateVersion.template_id == template_id,
        ).order_by(TemplateVersion.created_at.desc())
    )
    current_version = result.scalars().first()

    if current_version:
        # 停用其他版本
        result = await session.execute(
            model_select(TemplateVersion).where(
                TemplateVersion.template_id == template_id,
                TemplateVersion.id != current_version.id,
            )
        )
        for v in result.scalars().all():
            v.is_active = False

        current_version.is_active = True

    template.status = "official"
    template.updated_at = get_datetime_utc()
    await session.flush()
    await session.refresh(template)
    return template


# ===== 模板版本 CRUD =====


async def get_template_versions(
    session: AsyncSession,
    template_id: int,
) -> list[TemplateVersion]:
    """获取模板的所有版本"""
    result = await session.execute(
        model_select(TemplateVersion)
        .where(TemplateVersion.template_id == template_id)
        .order_by(TemplateVersion.created_at.desc())
    )
    return list(result.scalars().all())


async def get_template_version_fields(
    session: AsyncSession,
    version_id: int,
) -> list[TemplateField]:
    """获取版本的字段配置"""
    result = await session.execute(
        model_select(TemplateField)
        .where(TemplateField.version_id == version_id)
        .order_by(TemplateField.field_priority)
    )
    return list(result.scalars().all())


# ===== 任务 CRUD =====


async def create_ocr_task(
    session: AsyncSession,
    task_data: dict[str, Any],
) -> OcrTask:
    """创建 OCR 任务"""
    task = OcrTask(**task_data)
    session.add(task)
    await session.flush()
    return task


async def get_ocr_task(
    session: AsyncSession,
    task_id: int,
) -> OcrTask | None:
    """获取 OCR 任务"""
    result = await session.execute(
        model_select(OcrTask).where(
            OcrTask.id == task_id,
            OcrTask.is_deleted == False,
        )
    )
    return result.scalar_one_or_none()


async def get_ocr_tasks(
    session: AsyncSession,
    skip: int = 0,
    limit: int = 20,
    status: TaskStatus | None = None,
    task_type: str | None = None,
) -> tuple[list[OcrTask], int]:
    """获取 OCR 任务列表"""
    query = model_select(OcrTask).where(OcrTask.is_deleted == False)

    if status:
        query = query.where(OcrTask.status == status)
    if task_type:
        query = query.where(OcrTask.task_type == task_type)

    count_result = await session.execute(
        select(func.count()).select_from(query.subquery())
    )
    total = count_result.scalar() or 0

    query = query.offset(skip).limit(limit).order_by(OcrTask.created_at.desc())
    result = await session.execute(query)
    tasks = result.scalars().all()

    return list(tasks), total


async def update_ocr_task_progress(
    session: AsyncSession,
    task_id: int,
) -> OcrTask | None:
    """更新任务进度"""
    task = await get_ocr_task(session, task_id)
    if not task:
        return None

    # 统计子任务状态
    result = await session.execute(
        model_select(OcrSubtask).where(OcrSubtask.task_id == task_id)
    )
    subtasks = result.scalars().all()

    total = len(subtasks)
    completed = sum(1 for s in subtasks if s.status == SubtaskStatus.COMPLETED)
    failed = sum(1 for s in subtasks if s.status == SubtaskStatus.FAILED)

    task.total_count = total
    task.completed_count = completed
    task.failed_count = failed
    task.progress = ((completed + failed) / total * 100) if total > 0 else 0

    if task.progress >= 100:
        task.status = TaskStatus.COMPLETED if failed == 0 else TaskStatus.FAILED
        task.completed_at = get_datetime_utc()

    await session.flush()
    await session.refresh(task)
    return task


# ===== 子任务 CRUD =====


async def create_ocr_subtask(
    session: AsyncSession,
    subtask_data: dict[str, Any],
) -> OcrSubtask:
    """创建 OCR 子任务"""
    subtask = OcrSubtask(**subtask_data)
    session.add(subtask)
    await session.flush()
    return subtask


async def get_subtask(
    session: AsyncSession,
    subtask_id: int,
) -> OcrSubtask | None:
    """获取子任务"""
    result = await session.execute(
        model_select(OcrSubtask).where(OcrSubtask.id == subtask_id)
    )
    return result.scalar_one_or_none()


async def update_subtask_result(
    session: AsyncSession,
    subtask_id: int,
    results: list[dict[str, Any]],
) -> OcrSubtask | None:
    """更新子任务结果"""
    subtask = await get_subtask(session, subtask_id)
    if not subtask:
        return None

    # 删除旧结果
    old_results = await session.execute(
        model_select(OcrResult).where(OcrResult.subtask_id == subtask_id)
    )
    for r in old_results.scalars().all():
        await session.delete(r)

    # 插入新结果
    for r_data in results:
        result = OcrResult(
            subtask_id=subtask_id,
            field_name=r_data["field_name"],
            field_value=r_data.get("field_value"),
            field_bbox=r_data.get("field_bbox"),
            confidence=r_data.get("confidence"),
            source_field_id=r_data.get("source_field_id"),
        )
        session.add(result)

    subtask.status = SubtaskStatus.COMPLETED
    subtask.completed_at = get_datetime_utc()
    if "processing_time_ms" in results[0] if results else False:
        subtask.processing_time_ms = results[0].get("processing_time_ms")

    await session.flush()
    await session.refresh(subtask)
    return subtask


# ===== 模板验证 CRUD =====


async def create_template_validation(
    session: AsyncSession,
    validation_data: dict[str, Any],
) -> TemplateValidation:
    """创建模板验证记录"""
    validation = TemplateValidation(**validation_data)
    session.add(validation)
    await session.flush()
    return validation


async def get_template_validation(
    session: AsyncSession,
    validation_id: int,
) -> TemplateValidation | None:
    """获取模板验证记录"""
    result = await session.execute(
        model_select(TemplateValidation).where(
            TemplateValidation.id == validation_id,
            TemplateValidation.is_deleted == False,
        )
    )
    return result.scalar_one_or_none()


async def update_template_validation_result(
    session: AsyncSession,
    validation_id: int,
    result_json: dict[str, Any],
    status: str = "success",
) -> TemplateValidation | None:
    """更新模板验证结果"""
    validation = await get_template_validation(session, validation_id)
    if not validation:
        return None

    validation.ocr_result_json = result_json
    validation.status = status
    validation.progress = 100
    await session.flush()
    await session.refresh(validation)
    return validation


async def update_validation_satisfaction(
    session: AsyncSession,
    validation_id: int,
    rating: str,
    feedback: str | None,
) -> TemplateValidation | None:
    """更新验证满意度"""
    validation = await get_template_validation(session, validation_id)
    if not validation:
        return None

    validation.satisfaction_rating = rating
    validation.satisfaction_feedback = feedback
    await session.flush()
    await session.refresh(validation)
    return validation
