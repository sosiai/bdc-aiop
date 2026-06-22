"""
OCR API CRUD Operations
"""
import asyncio
import logging
import os
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select, func, cast, String, delete
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select as model_select

from app.core.external_db import external_db_manager, validate_identifier
from app.models import (
    OcrReturnField,
    OcrResult,
    OcrResultField,
    OcrResultUnion,
    OcrLookupRule,
    OcrSubtask,
    OcrTask,
    OcrTemplate,
    OcrTemplateBase,
    FieldConflict,
    DataSource,
    SubtaskStatus,
    TaskStatus,
    TaskType,
    TemplateField,
    TemplateFieldMapping,
    TemplateStatus,
    TemplateValidation,
    TemplateVersion,
    VersionChangeType,
    AlertRule,
    AlertRecord,
    PromptTemplate,
    OcrTemplateHistory,
    TemplateHistoryAction,
)

logger = logging.getLogger(__name__)

LOOKUP_STATUS_PENDING = "pending"
LOOKUP_STATUS_PROCESSING = "processing"
LOOKUP_STATUS_COMPLETED = "completed"
LOOKUP_STATUS_FAILED = "failed"


def get_datetime_utc() -> datetime:
    """返回 UTC 时间（timezone-naive，用于数据库存储）"""
    return datetime.utcnow()


def _field_bbox_parts(field_bbox: Any) -> tuple[int, int, int, int]:
    if not isinstance(field_bbox, (list, tuple)) or len(field_bbox) != 4:
        return 0, 0, 0, 0
    try:
        return tuple(int(float(v)) for v in field_bbox)  # type: ignore[return-value]
    except (TypeError, ValueError):
        return 0, 0, 0, 0


def _review_status_to_check_status(review_status: str | None) -> int:
    return {"confirmed": 1, "rejected": 2}.get(review_status or "pending", 0)


def _parse_lookup_date(value: str | None) -> str | None:
    if not value:
        return None
    value = str(value).strip()
    if not value:
        return None
    formats = ("%Y-%m-%d", "%Y/%m/%d", "%Y%m%d", "%d/%m/%Y", "%d-%m-%Y")
    for fmt in formats:
        try:
            return datetime.strptime(value, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    if len(value) >= 10:
        try:
            return datetime.strptime(value[:10], "%Y-%m-%d").strftime("%Y-%m-%d")
        except ValueError:
            return None
    return None


def _compare_lookup_value(
    compare_type: str,
    field_value: str | None,
    ori_field_value: str | None,
    compare_config: dict[str, Any] | None = None,
) -> int:
    if ori_field_value is None or str(ori_field_value).strip() in {"", "null", "None"}:
        return 0

    fv = str(field_value or "").strip()
    ov = str(ori_field_value or "").strip()
    compare_type = (compare_type or "exact").strip().lower()
    compare_config = compare_config or {}

    if compare_type == "date":
        fv_fmt = _parse_lookup_date(fv)
        ov_fmt = _parse_lookup_date(ov)
        if not fv_fmt or not ov_fmt:
            return 0
        return 1 if fv_fmt == ov_fmt else 0
    if compare_type == "contains":
        return 1 if ov and ov in fv else 0
    if compare_type == "enum":
        mapping = compare_config.get("mapping") or {}
        fv_mapped = str(mapping.get(fv, fv)).strip()
        ov_mapped = str(mapping.get(ov, ov)).strip()
        return 1 if fv_mapped == ov_mapped else 0
    return 1 if fv == ov else 0


def _lookup_match_rank(rule: OcrLookupRule, division_id: int, archive_type: str) -> tuple[int, int, int]:
    division_rank = 0 if rule.division_id == division_id else 1
    archive_rank = 0 if rule.archive_type == archive_type else 1
    return (division_rank, archive_rank, rule.priority)


def _resolve_lookup_key(result_obj: Any, lookup_key_source: str, fallback_obj: Any | None = None) -> Any:
    if lookup_key_source == "business_id":
        return getattr(result_obj, "business_id", None) or getattr(fallback_obj, "business_id", None)
    if lookup_key_source == "bizid":
        return getattr(result_obj, "bizid", None) or getattr(fallback_obj, "bizid", None)
    if lookup_key_source == "dyid":
        return getattr(result_obj, "dyid", None) or getattr(fallback_obj, "dyid", None)
    if lookup_key_source == "imgno":
        return getattr(result_obj, "imgno", None) or getattr(fallback_obj, "imgno", None)
    if lookup_key_source == "archive_id":
        return getattr(result_obj, "archive_id", None) or getattr(fallback_obj, "archive_id", None)
    return None


def _build_lookup_table_name(datasource: DataSource, lookup_table: str) -> str:
    validate_identifier(lookup_table, "lookup_table")
    if "." in lookup_table or not datasource.schema_name:
        return lookup_table
    schema_name = validate_identifier(datasource.schema_name, "schema_name")
    return f"{schema_name}.{lookup_table}"


# ===== 模板 CRUD =====


async def create_template(
    session: AsyncSession,
    template_create: dict[str, Any],
) -> OcrTemplate:
    """创建 OCR 模板"""
    # 检查模板名称是否已存在
    template_name = template_create.get("name")
    if template_name:
        existing = await session.execute(
            model_select(OcrTemplate).where(
                OcrTemplate.name == template_name,
                OcrTemplate.is_deleted == False,
            )
        )
        if existing.scalar_one_or_none():
            raise ValueError(f"模板名称 '{template_name}' 已存在")

    template = OcrTemplate(**template_create)
    session.add(template)
    await session.flush()
    template_division_id = template.division_id if template.division_id is not None else 0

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
            division_id=template_division_id,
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
                division_id=template_division_id,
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
                    division_id=template_division_id,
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
    division_ids: list[int] | None = None,
) -> tuple[list[OcrTemplate], int]:
    """获取模板列表

    Args:
        session: 数据库会话
        skip: 跳过记录数
        limit: 返回记录数
        archive_type: 按档案类型筛选
        status: 按状态筛选
        division_ids: 按区县ID列表筛选（数据访问隔离）
    """
    query = model_select(OcrTemplate).where(OcrTemplate.is_deleted == False)

    # 数据访问隔离：按区县过滤
    if division_ids is not None and len(division_ids) > 0:
        query = query.where(
            (OcrTemplate.division_id.in_(division_ids))
            | (OcrTemplate.division_id.is_(None))
        )
    elif division_ids is not None and len(division_ids) == 0:
        # 用户没有任何区县权限，返回空列表
        return [], 0

    if archive_type:
        query = query.where(OcrTemplate.archive_type == archive_type)
    if status:
        # 统一转换为小写进行验证和比较
        status_lower = status.lower()
        try:
            TemplateStatus(status_lower)
        except ValueError:
            return [], 0
        # 使用 cast 将枚举转换为字符串进行比较
        query = query.where(OcrTemplate.status.cast(String) == status_lower)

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

    # 检查模板名称是否与其他模板冲突（排除自身）
    new_name = template_update.get("name")
    if new_name and new_name != template.name:
        existing = await session.execute(
            model_select(OcrTemplate).where(
                OcrTemplate.name == new_name,
                OcrTemplate.id != template_id,
                OcrTemplate.is_deleted == False,
            )
        )
        if existing.scalar_one_or_none():
            raise ValueError(f"模板名称 '{new_name}' 已存在")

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
            division_id=template.division_id if template.division_id is not None else 0,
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


async def get_active_template_version(
    session: AsyncSession,
    template_id: int,
) -> TemplateVersion | None:
    """获取模板的激活版本"""
    result = await session.execute(
        model_select(TemplateVersion)
        .where(
            TemplateVersion.template_id == template_id,
            TemplateVersion.is_active == True,
        )
        .order_by(TemplateVersion.created_at.desc())
    )
    return result.scalar_one_or_none()


async def get_latest_template_version(
    session: AsyncSession,
    template_id: int,
) -> TemplateVersion | None:
    """获取模板的最新版本（不检查激活状态）"""
    result = await session.execute(
        model_select(TemplateVersion)
        .where(TemplateVersion.template_id == template_id)
        .order_by(TemplateVersion.created_at.desc())
    )
    return result.scalar_one_or_none()


async def get_template_version(
    session: AsyncSession,
    version_id: int,
) -> TemplateVersion | None:
    """根据版本ID获取模板版本"""
    result = await session.execute(
        model_select(TemplateVersion).where(TemplateVersion.id == version_id)
    )
    return result.scalar_one_or_none()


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


async def rollback_template_version(
    session: AsyncSession,
    template_id: int,
    version_id: int,
) -> OcrTemplate | None:
    """回滚模板到指定版本

    将指定版本设为激活版本，并将模板的基础字段更新为该版本的数据。
    同时停用其他版本。
    """
    template = await get_template(session, template_id)
    if not template:
        return None

    # 获取要回滚到的版本
    result = await session.execute(
        model_select(TemplateVersion).where(
            TemplateVersion.id == version_id,
            TemplateVersion.template_id == template_id,
        )
    )
    target_version = result.scalar_one_or_none()
    if not target_version:
        return None

    # 停用所有版本
    result = await session.execute(
        model_select(TemplateVersion).where(
            TemplateVersion.template_id == template_id,
        )
    )
    for v in result.scalars().all():
        v.is_active = False

    # 激活目标版本
    target_version.is_active = True

    # 更新模板的基础字段为该版本的快照
    template.system_prompt = target_version.system_prompt
    template.user_prompt = target_version.user_prompt
    template.output_schema = target_version.output_schema
    template.updated_at = get_datetime_utc()

    await session.flush()
    await session.refresh(template)
    return template


# ===== 任务 CRUD =====


async def create_ocr_task(
    session: AsyncSession,
    task_data: dict[str, Any],
) -> OcrTask:
    """创建 OCR 任务"""
    # 生成 task_no
    import time
    task_no = f"OCR-{int(time.time() * 1000)}"
    task_data["task_no"] = task_no

    task = OcrTask(**task_data)
    session.add(task)
    await session.flush()
    return task


async def find_active_task_for_archive_template(
    session: AsyncSession,
    archive_id: int,
    template_id: int,
) -> OcrTask | None:
    """查询同档案同模板的进行中任务（用于防重入）"""
    result = await session.execute(
        model_select(OcrTask)
        .join(OcrSubtask, OcrSubtask.task_id == OcrTask.id)
        .where(
            OcrTask.is_deleted == False,
            OcrSubtask.is_deleted == False,
            OcrTask.template_id == template_id,
            OcrSubtask.archive_id == archive_id,
            cast(OcrTask.status, String).in_([
                TaskStatus.PENDING.value,
                TaskStatus.PROCESSING.value,
            ]),
        )
        .order_by(OcrTask.id.desc())
    )
    return result.scalars().first()


async def find_template_for_archive_type(
    session: AsyncSession,
    archive_type: str,
    division_id: int | None = None,
) -> OcrTemplate | None:
    """按档案类型匹配模板，优先 official，其次最近更新"""
    query = (
        model_select(OcrTemplate)
        .where(
            OcrTemplate.is_deleted == False,
            OcrTemplate.archive_type == archive_type,
        )
        .order_by(
            (cast(OcrTemplate.status, String) == TemplateStatus.OFFICIAL.value).desc(),
            OcrTemplate.updated_at.desc(),
            OcrTemplate.id.desc(),
        )
    )
    if division_id is not None:
        query = query.where(
            (OcrTemplate.division_id == division_id)
            | (OcrTemplate.division_id.is_(None))
        )
    result = await session.execute(query)
    return result.scalars().first()


async def get_ocr_task(
    session: AsyncSession,
    task_id: int,
) -> OcrTask | None:
    """获取 OCR 任务"""
    result = await session.execute(
        model_select(OcrTask)
        .where(
            OcrTask.id == task_id,
            OcrTask.is_deleted == False,
        )
        .options(selectinload(OcrTask.subtasks))
    )
    return result.scalar_one_or_none()


async def get_ocr_tasks(
    session: AsyncSession,
    skip: int = 0,
    limit: int = 20,
    status: TaskStatus | None = None,
    task_type: str | None = None,
    division_ids: list[int] | None = None,
    batch_id: int | None = None,
) -> tuple[list[OcrTask], int]:
    """获取 OCR 任务列表

    Args:
        session: 数据库会话
        skip: 跳过记录数
        limit: 返回记录数
        status: 按状态筛选
        task_type: 按类型筛选
        division_ids: 按区县ID列表筛选（数据访问隔离）
        batch_id: 按批次ID筛选
    """
    query = model_select(OcrTask).where(OcrTask.is_deleted == False)

    # 数据访问隔离：按区县过滤
    if division_ids is not None and len(division_ids) > 0:
        query = query.where(OcrTask.division_id.in_(division_ids))
    elif division_ids is not None and len(division_ids) == 0:
        # 用户没有任何区县权限，返回空列表
        return [], 0

    if status:
        query = query.where(cast(OcrTask.status, String) == status.value)
    if task_type:
        query = query.where(OcrTask.task_type == task_type)
    if batch_id is not None:
        query = query.where(OcrTask.batch_id == batch_id)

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

    # 当所有子任务都到达终态时，判断任务最终状态
    if completed + failed == total and total > 0:
        if failed == 0:
            task.status = TaskStatus.COMPLETED
        else:
            task.status = TaskStatus.FAILED
        task.completed_at = get_datetime_utc()

    await session.flush()
    await session.refresh(task)
    return task


# ===== 子任务 CRUD =====


def build_imgno(
    business_id: str | None,
    dyid: str | None,
    img_type: str | None,
    img_batch: int = 1,
) -> str | None:
    """
    构建规范化 imgno，格式：{business_id}_{dyid}_{img_type}-{img_batch}

    兼容 bdc_ocr_v1.7 的 imgno 编码规范，供 topic exchange 消费者解析。
    business_id 和 img_type 为必填，dyid 缺失时用 "0" 占位。
    """
    if not business_id or not img_type:
        return None
    safe_dyid = (dyid or "").strip() or "0"
    return f"{business_id}_{safe_dyid}_{img_type}-{img_batch}"


async def create_ocr_subtask(
    session: AsyncSession,
    subtask_data: dict[str, Any],
) -> OcrSubtask:
    """创建 OCR 子任务，自动补全 subtask_no/business_id/imgno"""
    import time
    # 生成 subtask_no
    if "subtask_no" not in subtask_data or not subtask_data["subtask_no"]:
        subtask_data["subtask_no"] = f"SUB-{int(time.time() * 1000)}"
    # 生成 business_id
    if "business_id" not in subtask_data or not subtask_data["business_id"]:
        subtask_data["business_id"] = f"BIZ-{int(time.time() * 1000)}"
    # 生成 archive_type
    if "archive_type" not in subtask_data or not subtask_data["archive_type"]:
        subtask_data["archive_type"] = "UNKNOWN"
    if "division_id" not in subtask_data or subtask_data["division_id"] is None:
        task_id = subtask_data.get("task_id")
        if task_id is not None:
            task = await get_ocr_task(session, int(task_id))
            subtask_data["division_id"] = task.division_id if task else 0
        else:
            subtask_data["division_id"] = 0

    # 自动生成规范化 imgno（若调用方未提供）
    if not subtask_data.get("imgno"):
        generated = build_imgno(
            business_id=subtask_data.get("business_id"),
            dyid=subtask_data.get("dyid"),
            img_type=subtask_data.get("ocr_image_type") or subtask_data.get("archive_type"),
            img_batch=int(subtask_data.get("img_batch") or 1),
        )
        if generated:
            subtask_data["imgno"] = generated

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


async def update_subtask_from_worker_result(
    session: AsyncSession,
    subtask_id: int,
    status: str,
    result_json: dict[str, Any] | None = None,
    error_message: str | None = None,
    processing_time_ms: int | None = None,
    archive_client=None,
) -> tuple[OcrSubtask | None, OcrTask | None]:
    """
    从 Worker 回调更新子任务结果

    Args:
        session: 数据库会话
        subtask_id: 子任务ID
        status: 处理状态 SUCCESS/FAILED
        result_json: OCR 结果 JSON
        error_message: 错误信息
        processing_time_ms: 处理耗时
        archive_client: 档案客户端实例（用于创建校验任务）

    Returns:
        (subtask, task): 更新后的子任务和主任务
    """
    from app.core.config import settings

    subtask = await get_subtask(session, subtask_id)
    if not subtask:
        return None, None

    task = await get_ocr_task(session, subtask.task_id)
    if not task:
        return subtask, None

    if status == "SUCCESS":
        subtask.status = SubtaskStatus.COMPLETED
        subtask.completed_at = get_datetime_utc()
        subtask.error_message = None

        if result_json:
            old_results = await session.execute(
                model_select(OcrResult).where(OcrResult.subtask_id == subtask_id)
            )
            result = old_results.scalars().first()
            if result:
                result.business_id = subtask.business_id if subtask else f"BIZ-{subtask_id}"
                result.business_type = "VALIDATION"
                result.division_id = subtask.division_id if subtask and hasattr(subtask, 'division_id') else 0
                result.archive_id = subtask.archive_id if subtask and hasattr(subtask, 'archive_id') else None
                result.archive_type = subtask.archive_type if subtask and hasattr(subtask, 'archive_type') else "UNKNOWN"
                result.ocr_result_json = result_json
                result.parse_status = "pending"
                result.parse_error = None
                result.bizid = subtask.business_id
                result.dyid = subtask.dyid
                result.img_type = subtask.ocr_image_type or subtask.archive_type
                result.imgno = subtask.imgno
                result.datasource = subtask.datasource
                result.batch_no = subtask.batch_no
                result.img_uuids = subtask.img_uuids
                result.img_batch = subtask.img_batch
                result.is_processed = 0
                result.updated_at = get_datetime_utc()
            else:
                result = OcrResult(
                    subtask_id=subtask_id,
                    business_id=subtask.business_id if subtask else f"BIZ-{subtask_id}",
                    business_type="VALIDATION",  # 验证任务的业务类型
                    division_id=subtask.division_id if subtask and hasattr(subtask, 'division_id') else 0,
                    archive_id=subtask.archive_id if subtask and hasattr(subtask, 'archive_id') else None,
                    archive_type=subtask.archive_type if subtask and hasattr(subtask, 'archive_type') else "UNKNOWN",
                    ocr_result_json=result_json,  # 完整的 OCR 结果 JSON
                    parse_status="pending",  # 等待后续解析流程处理
                    bizid=subtask.business_id,
                    dyid=subtask.dyid,
                    img_type=subtask.ocr_image_type or subtask.archive_type,
                    imgno=subtask.imgno,
                    datasource=subtask.datasource,
                    batch_no=subtask.batch_no,
                    img_uuids=subtask.img_uuids,
                    img_batch=subtask.img_batch,
                    is_processed=0,
                )
            session.add(result)
    else:  # FAILED
        subtask.status = SubtaskStatus.FAILED
        subtask.completed_at = get_datetime_utc()
        subtask.error_message = error_message

    if processing_time_ms:
        subtask.processing_time_ms = processing_time_ms

    await session.flush()
    await session.refresh(subtask)

    # 更新主任务进度
    await update_ocr_task_progress(session, task.id)
    await session.refresh(task)

    # 如果是验证任务，同步更新验证记录状态
    if task.task_type == TaskType.VALIDATION:
        validation_result = await session.execute(
            model_select(TemplateValidation).where(
                TemplateValidation.task_id == task.id,
                TemplateValidation.is_deleted == False,
            )
        )
        validation = validation_result.scalar_one_or_none()
        if validation:
            validation.status = task.status.value if hasattr(task.status, 'value') else task.status
            validation.progress = task.progress
            if task.status == TaskStatus.COMPLETED:
                validation.status = "success"
                validation.progress = 100.0
            elif task.status == TaskStatus.FAILED:
                validation.status = "failed"
            elif task.progress > 0 and validation.status == "pending":
                validation.status = "processing"
            if result_json:
                validation.ocr_result_json = result_json
            await session.flush()

            # 根据置信度阈值创建校验任务（使用统一审核规则）
            if (
                status == "SUCCESS"
                and result_json and "fields" in result_json
                and archive_client is not None
            ):
                from app.services.field_mapping import auto_audit_field

                for field_data in result_json.get("fields", []):
                    # 使用统一审核函数
                    audit_result = auto_audit_field({
                        "field_value": field_data.get("value"),
                        "field_confidence": field_data.get("confidence"),
                    })

                    # 仅对需要审核的字段创建校验任务
                    if audit_result["audit_status"] == "pending":
                        await _create_verification_task(
                            archive_client=archive_client,
                            validation_id=validation.id,
                            archive_id=subtask.archive_id,
                            field_data=field_data,
                            verification_type="LOW_CONFIDENCE",
                        )

    return subtask, task


async def _create_verification_task(
    archive_client,
    validation_id: int,
    archive_id: int,
    field_data: dict,
    verification_type: str = "LOW_CONFIDENCE",
) -> None:
    """创建校验任务到 archive-api"""
    try:
        task_data = {
            "validation_id": validation_id,
            "archive_id": archive_id,
            "field_name": field_data.get("field_name", ""),
            "ocr_value": field_data.get("field_value") or "",
            "confidence": field_data.get("confidence") or 0.0,
            "verification_type": verification_type,
        }
        await archive_client.create_verification_task(task_data)
    except Exception:
        # 校验任务创建失败不影响主流程，仅记录日志
        pass


async def retry_subtask(
    session: AsyncSession,
    subtask_id: int,
    archive_client,  # archive_client instance
) -> tuple[OcrSubtask | None, OcrTask | None]:
    """
    重试失败的子任务

    Args:
        session: 数据库会话
        subtask_id: 子任务ID
        archive_client: 档案客户端实例

    Returns:
        (subtask, task): 更新后的子任务和主任务
    """
    from app.core.interface_config_client import get_ocr_flow_config

    subtask = await get_subtask(session, subtask_id)
    if not subtask:
        return None, None

    if subtask.status != SubtaskStatus.FAILED:
        return None, None

    task = await get_ocr_task(session, subtask.task_id)
    if not task:
        return subtask, None

    # 获取模板版本信息
    template_version = await get_template_version(session, subtask.template_version_id)
    if not template_version:
        return None, None

    # 获取模板信息
    template = await get_template(session, task.template_id)
    if not template:
        return None, None

    # 获取档案信息
    archive = await archive_client.get_archive(subtask.archive_id)
    if not archive:
        return None, None

    # 获取档案文件路径
    files = await archive_client.get_archive_files(subtask.archive_id)
    file_paths = [f["file_path"] for f in files if f.get("file_path")]
    if not file_paths:
        return None, None

    # 获取 OCR Flow 配置（仅当 model_provider=internal 时使用）
    ocr_flow_config = None
    if template.model_provider.value == "internal":
        ocr_flow_config = await get_ocr_flow_config(session)
        if not ocr_flow_config:
            return None, None

    # 重置子任务状态
    subtask.status = SubtaskStatus.PENDING
    # 手动重试重置重试计数，否则 worker 的 range(retry_count, max_retries) 不会执行任何尝试
    subtask.retry_count = 0
    subtask.error_message = None
    subtask.started_at = None
    subtask.completed_at = None

    # 获取 division_id
    division_id = archive.get("division_id", 0) if archive else 0

    # 构建 MQ 消息体
    payload = {
        "task_id": str(task.id),
        "subtask_id": str(subtask.id),
        "division_id": division_id,
        "archive_id": str(subtask.archive_id),
        "archive_type": subtask.archive_type,
        "imgno": subtask.archive_id,
        "img_type": subtask.archive_type,
        "file_paths": file_paths,
        "model_provider": template.model_provider.value,
        "concurrency": task.concurrency or 1,
        "ollama_config": {
            "model_name": template.model_name,
            "system_prompt": template_version.system_prompt or "",
            "user_prompt": template_version.user_prompt or "",
            "timeout": 120,
        },
        "ocr_flow_config": ocr_flow_config,
        "output_schema": template_version.output_schema,
    }

    # 发送 MQ 消息
    from app.core.mq import mq_producer
    from app.core.config import settings, get_ocr_processing_config

    payload["ocr_processing_config"] = get_ocr_processing_config(subtask.archive_type)

    queue_name = subtask.queue_name or settings.OCR_QUEUE_NORMAL
    priority = task.priority.value if hasattr(task.priority, 'value') else task.priority

    message_id = await mq_producer.publish_task(
        queue_name=queue_name,
        payload=payload,
        priority=priority,
    )

    # 更新子任务的 message_id
    subtask.message_id = message_id

    await session.flush()
    await session.refresh(subtask)

    return subtask, task


async def retry_single_subtask(
    session: AsyncSession,
    subtask_id: int,
    archive_client,
) -> bool:
    """
    重试单个失败的子任务（用于任务级重试）

    Args:
        session: 数据库会话
        subtask_id: 子任务ID
        archive_client: 档案客户端实例

    Returns:
        bool: 是否成功重试
    """
    from app.core.interface_config_client import get_ocr_flow_config

    subtask = await get_subtask(session, subtask_id)
    if not subtask:
        return False

    if subtask.status != SubtaskStatus.FAILED:
        return False

    task = await get_ocr_task(session, subtask.task_id)
    if not task:
        return False

    # 获取模板版本信息
    template_version = await get_template_version(session, subtask.template_version_id)
    if not template_version:
        return False

    # 获取模板信息
    template = await get_template(session, task.template_id)
    if not template:
        return False

    # 获取档案信息
    archive = await archive_client.get_archive(subtask.archive_id)
    if not archive:
        return False

    # 获取档案文件路径
    files = await archive_client.get_archive_files(subtask.archive_id)
    file_paths = [f["file_path"] for f in files if f.get("file_path")]
    if not file_paths:
        return False

    # 获取 OCR Flow 配置（仅当 model_provider=internal 时使用）
    ocr_flow_config = None
    if template.model_provider.value == "internal":
        ocr_flow_config = await get_ocr_flow_config(session)
        if not ocr_flow_config:
            return False

    # 重置子任务状态
    subtask.status = SubtaskStatus.PENDING
    # 手动重试重置重试计数，否则 worker 的 range(retry_count, max_retries) 不会执行任何尝试
    subtask.retry_count = 0
    subtask.error_message = None
    subtask.started_at = None
    subtask.completed_at = None

    # 获取 division_id
    division_id = archive.get("division_id", 0) if archive else 0

    # 构建 MQ 消息体
    payload = {
        "task_id": str(task.id),
        "subtask_id": str(subtask.id),
        "division_id": division_id,
        "archive_id": str(subtask.archive_id),
        "archive_type": subtask.archive_type,
        "imgno": subtask.archive_id,
        "img_type": subtask.archive_type,
        "file_paths": file_paths,
        "model_provider": template.model_provider.value,
        "concurrency": task.concurrency or 1,
        "ollama_config": {
            "model_name": template.model_name,
            "system_prompt": template_version.system_prompt or "",
            "user_prompt": template_version.user_prompt or "",
            "timeout": 120,
        },
        "ocr_flow_config": ocr_flow_config,
        "output_schema": template_version.output_schema,
    }

    # 发送 MQ 消息
    from app.core.mq import mq_producer
    from app.core.config import settings, get_ocr_processing_config

    payload["ocr_processing_config"] = get_ocr_processing_config(subtask.archive_type)

    queue_name = subtask.queue_name or settings.OCR_QUEUE_NORMAL
    priority = task.priority.value if hasattr(task.priority, 'value') else task.priority

    message_id = await mq_producer.publish_task(
        queue_name=queue_name,
        payload=payload,
        priority=priority,
    )

    # 更新子任务的 message_id
    subtask.message_id = message_id

    await session.flush()
    return True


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
    validated_by: int | None = None,
) -> TemplateValidation | None:
    """更新验证满意度"""
    validation = await get_template_validation(session, validation_id)
    if not validation:
        return None

    validation.satisfaction_rating = rating
    validation.satisfaction_feedback = feedback
    if validated_by is not None:
        validation.validated_by = validated_by
    await session.flush()
    await session.refresh(validation)
    return validation


async def get_template_validations(
    session: AsyncSession,
    skip: int = 0,
    limit: int = 20,
    template_id: int | None = None,
    status: str | None = None,
    division_ids: list[int] | None = None,
) -> tuple[list[TemplateValidation], int]:
    """获取模板验证列表（支持分页和筛选）

    Args:
        session: 数据库会话
        skip: 跳过记录数
        limit: 返回记录数
        template_id: 按模板ID筛选
        status: 按状态筛选
        division_ids: 按区县ID列表筛选（数据访问隔离）
    """
    query = model_select(TemplateValidation).where(TemplateValidation.is_deleted == False)

    # 数据访问隔离：按区县过滤
    if division_ids is not None and len(division_ids) > 0:
        query = query.where(TemplateValidation.division_id.in_(division_ids))
    elif division_ids is not None and len(division_ids) == 0:
        # 用户没有任何区县权限，返回空列表
        return [], 0

    if template_id is not None:
        query = query.where(TemplateValidation.template_id == template_id)
    if status is not None:
        query = query.where(TemplateValidation.status == status)

    # 获取总数
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await session.execute(count_query)
    total = count_result.scalar() or 0

    # 分页查询
    query = query.offset(skip).limit(limit).order_by(TemplateValidation.created_at.desc())
    result = await session.execute(query)
    validations = result.scalars().all()

    return list(validations), total


async def get_validation_with_results(
    session: AsyncSession,
    validation_id: int,
) -> tuple[TemplateValidation | None, list[OcrSubtask], list[OcrResult]]:
    """获取验证详情及所有子任务结果和字段结果"""
    validation = await get_template_validation(session, validation_id)
    if not validation:
        return None, [], []

    # 获取关联的任务和子任务
    task = await get_ocr_task(session, validation.task_id) if validation.task_id else None
    if not task:
        return validation, [], []

    subtasks_result = await session.execute(
        model_select(OcrSubtask).where(
            OcrSubtask.task_id == task.id,
            OcrSubtask.is_deleted == False,
        )
    )
    subtasks = list(subtasks_result.scalars().all())

    # 获取所有子任务的OCR结果
    subtask_ids = [s.id for s in subtasks]
    if subtask_ids:
        results_result = await session.execute(
            model_select(OcrResult).where(OcrResult.subtask_id.in_(subtask_ids))
        )
        results = list(results_result.scalars().all())
    else:
        results = []

    return validation, subtasks, results


# ===== 字段冲突 CRUD =====


async def get_conflicts_by_validation(
    session: AsyncSession,
    validation_id: int,
    subtask_ids: list[int] | None = None,
) -> list[FieldConflict]:
    """获取验证记录关联的字段冲突"""
    if not subtask_ids:
        return []

    # 获取子任务的 business_id 列表
    subtask_result = await session.execute(
        model_select(OcrSubtask.business_id).where(
            OcrSubtask.id.in_(subtask_ids)
        )
    )
    business_ids = [r[0] for r in subtask_result.fetchall()]

    if not business_ids:
        return []

    # 使用 business_id 查询冲突表（因为 bdc_field_conflict 表用的是 business_id 而不是 subtask_id）
    query = model_select(FieldConflict).where(
        FieldConflict.business_id.in_(business_ids)
    )
    result = await session.execute(query)
    return list(result.scalars().all())


async def resolve_conflict(
    session: AsyncSession,
    conflict_id: int,
    resolved_value: str,
    resolution: str = "manual",
) -> FieldConflict | None:
    """解决单个字段冲突"""
    result = await session.execute(
        model_select(FieldConflict).where(FieldConflict.id == conflict_id)
    )
    conflict = result.scalar_one_or_none()
    if not conflict:
        return None

    conflict.selected_value = resolved_value
    conflict.select_reason = resolution
    await session.flush()
    await session.refresh(conflict)
    return conflict


async def batch_resolve_conflicts(
    session: AsyncSession,
    conflict_updates: list[dict[str, Any]],
) -> list[FieldConflict]:
    """批量解决字段冲突"""
    resolved = []
    for update in conflict_updates:
        conflict_id = update.get("conflict_id")
        resolved_value = update.get("resolved_value")
        resolution = update.get("resolution", "manual")

        if conflict_id and resolved_value:
            conflict = await resolve_conflict(
                session, conflict_id, resolved_value, resolution
            )
            if conflict:
                resolved.append(conflict)

    return resolved


# ===== 统计查询 =====


async def get_statistics_overview(
    session: AsyncSession,
    division_ids: list[int] | None = None,
) -> dict:
    """
    获取统计概览

    Args:
        session: 数据库会话
        division_ids: 按区县ID列表筛选（数据访问隔离）

    Returns:
        统计概览字典
    """
    from datetime import date
    today = date.today()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    # 基础查询条件
    def apply_division_filter(query):
        if division_ids is not None and len(division_ids) > 0:
            return query.where(OcrTask.division_id.in_(division_ids))
        return query

    # 1. 今日处理量（子任务维度，需要通过 JOIN 获取 division_id）
    subtask_query = model_select(OcrSubtask).join(
        OcrTask, OcrTask.id == OcrSubtask.task_id
    ).where(
        OcrSubtask.completed_at >= today_start,
        OcrSubtask.completed_at <= today_end,
        cast(OcrSubtask.status, String) == "COMPLETED",
    )
    if division_ids is not None and len(division_ids) > 0:
        subtask_query = subtask_query.where(OcrTask.division_id.in_(division_ids))
    today_result = await session.execute(select(func.count()).select_from(subtask_query.subquery()))
    today_processed = today_result.scalar() or 0

    # 2. 今日总子任务数（需要通过 JOIN 获取 division_id）
    today_total_query = model_select(OcrSubtask).join(
        OcrTask, OcrTask.id == OcrSubtask.task_id
    ).where(
        OcrSubtask.created_at >= today_start,
        OcrSubtask.created_at <= today_end,
    )
    if division_ids is not None and len(division_ids) > 0:
        today_total_query = today_total_query.where(OcrTask.division_id.in_(division_ids))
    today_total_result = await session.execute(select(func.count()).select_from(today_total_query.subquery()))
    today_total = today_total_result.scalar() or 0

    # 3. 今日识别成功率
    today_success_rate = (today_processed / today_total * 100) if today_total > 0 else 0.0

    # 4. 平均处理时间（需要通过 JOIN 获取 division_id）
    avg_time_query = model_select(func.avg(OcrSubtask.processing_time_ms)).join(
        OcrTask, OcrTask.id == OcrSubtask.task_id
    ).where(
        OcrSubtask.processing_time_ms.isnot(None),
        cast(OcrSubtask.status, String) == "COMPLETED",
    )
    if division_ids is not None and len(division_ids) > 0:
        avg_time_query = avg_time_query.where(OcrTask.division_id.in_(division_ids))
    avg_time_result = await session.execute(avg_time_query)
    avg_time = avg_time_result.scalar() or 0.0

    # 5. 任务状态统计（主任务维度）
    task_query = model_select(OcrTask).where(OcrTask.is_deleted == False)
    if division_ids is not None and len(division_ids) > 0:
        task_query = task_query.where(OcrTask.division_id.in_(division_ids))

    pending_query = task_query.where(cast(OcrTask.status, String) == "PENDING")
    pending_result = await session.execute(select(func.count()).select_from(pending_query.subquery()))
    pending_tasks = pending_result.scalar() or 0

    processing_query = task_query.where(cast(OcrTask.status, String) == "PROCESSING")
    processing_result = await session.execute(select(func.count()).select_from(processing_query.subquery()))
    processing_tasks = processing_result.scalar() or 0

    completed_query = task_query.where(cast(OcrTask.status, String) == "COMPLETED")
    completed_result = await session.execute(select(func.count()).select_from(completed_query.subquery()))
    completed_tasks = completed_result.scalar() or 0

    failed_query = task_query.where(cast(OcrTask.status, String) == "FAILED")
    failed_result = await session.execute(select(func.count()).select_from(failed_query.subquery()))
    failed_tasks = failed_result.scalar() or 0

    return {
        "today_processed": today_processed,
        "today_total": today_total,
        "today_success_rate": round(today_success_rate, 2),
        "avg_processing_time_ms": round(avg_time, 2) if avg_time else 0.0,
        "pending_tasks": pending_tasks,
        "processing_tasks": processing_tasks,
        "completed_tasks": completed_tasks,
        "failed_tasks": failed_tasks,
        "queue_backlog": await _get_queue_backlog_from_rabbitmq(),
    }


async def _get_queue_backlog_from_rabbitmq() -> dict[str, int]:
    """
    从 RabbitMQ 获取真实队列积压

    Returns:
        队列积压字典 {"high": int, "normal": int, "low": int}
    """
    from app.core.mq import mq_producer
    from app.core.config import settings

    if os.getenv("PYTEST_CURRENT_TEST"):
        return {"high": 0, "normal": 0, "low": 0}

    try:
        # 并行获取三个队列的消息数
        timeout_seconds = 2
        high_count, normal_count, low_count = await asyncio.wait_for(
            asyncio.gather(
                mq_producer.get_queue_message_count(settings.OCR_QUEUE_HIGH),
                mq_producer.get_queue_message_count(settings.OCR_QUEUE_NORMAL),
                mq_producer.get_queue_message_count(settings.OCR_QUEUE_LOW),
            ),
            timeout=timeout_seconds,
        )
        return {
            "high": high_count,
            "normal": normal_count,
            "low": low_count,
        }
    except Exception as e:
        # 如果 RabbitMQ 不可用，返回默认值
        logger.warning(f"获取队列积压失败: {e}")
        return {"high": 0, "normal": 0, "low": 0}


async def get_task_trend(
    session: AsyncSession,
    days: int = 7,
    division_ids: list[int] | None = None,
) -> list[dict]:
    """
    获取任务趋势（近N天）

    Args:
        session: 数据库会话
        days: 天数
        division_ids: 按区县ID列表筛选（数据访问隔离）

    Returns:
        每日趋势列表
    """
    from datetime import date, timedelta

    trend_data = []
    today = date.today()

    for i in range(days - 1, -1, -1):
        target_date = today - timedelta(days=i)
        day_start = datetime.combine(target_date, datetime.min.time())
        day_end = datetime.combine(target_date, datetime.max.time())

        # 新建任务数
        created_query = select(func.count(OcrTask.id)).where(
            OcrTask.created_at >= day_start,
            OcrTask.created_at <= day_end,
        )
        if division_ids is not None and len(division_ids) > 0:
            created_query = created_query.where(OcrTask.division_id.in_(division_ids))
        created_result = await session.execute(created_query)
        created_count = created_result.scalar() or 0

        # 完成任务数（通过 JOIN 获取 division_id）
        completed_query = select(func.count(OcrSubtask.id)).join(
            OcrTask, OcrTask.id == OcrSubtask.task_id
        ).where(
            OcrSubtask.completed_at >= day_start,
            OcrSubtask.completed_at <= day_end,
            cast(OcrSubtask.status, String) == "COMPLETED",
        )
        if division_ids is not None and len(division_ids) > 0:
            completed_query = completed_query.where(OcrTask.division_id.in_(division_ids))
        completed_result = await session.execute(completed_query)
        completed_count = completed_result.scalar() or 0

        # 成功任务数（通过 JOIN 获取 division_id）
        success_query = select(func.count(OcrSubtask.id)).join(
            OcrTask, OcrTask.id == OcrSubtask.task_id
        ).where(
            OcrSubtask.completed_at >= day_start,
            OcrSubtask.completed_at <= day_end,
            cast(OcrSubtask.status, String) == "COMPLETED",
        )
        if division_ids is not None and len(division_ids) > 0:
            success_query = success_query.where(OcrTask.division_id.in_(division_ids))
        success_result = await session.execute(success_query)
        success_count = success_result.scalar() or 0

        # 失败任务数（通过 JOIN 获取 division_id）
        failed_query = select(func.count(OcrSubtask.id)).join(
            OcrTask, OcrTask.id == OcrSubtask.task_id
        ).where(
            OcrSubtask.completed_at >= day_start,
            OcrSubtask.completed_at <= day_end,
            cast(OcrSubtask.status, String) == "FAILED",
        )
        if division_ids is not None and len(division_ids) > 0:
            failed_query = failed_query.where(OcrTask.division_id.in_(division_ids))
        failed_result = await session.execute(failed_query)
        failed_count = failed_result.scalar() or 0

        success_rate = (success_count / completed_count * 100) if completed_count > 0 else 0.0

        trend_data.append({
            "date": target_date.isoformat(),
            "created_count": created_count,
            "completed_count": completed_count,
            "success_count": success_count,
            "failed_count": failed_count,
            "success_rate": round(success_rate, 2),
        })

    return trend_data


async def get_archive_type_stats(
    session: AsyncSession,
    division_ids: list[int] | None = None,
) -> list[dict]:
    """
    获取档案类型统计

    Args:
        session: 数据库会话
        division_ids: 按区县ID列表筛选（数据访问隔离）

    Returns:
        各档案类型统计列表
    """
    # 获取所有档案类型的统计（通过 JOIN 获取 division_id）
    query = select(
        OcrSubtask.archive_type,
        func.count(OcrSubtask.id).label("total_count"),
    ).join(
        OcrTask, OcrTask.id == OcrSubtask.task_id
    ).group_by(OcrSubtask.archive_type)

    if division_ids is not None and len(division_ids) > 0:
        query = query.where(OcrTask.division_id.in_(division_ids))

    result = await session.execute(query)
    rows = result.all()

    stats_data = []
    for row in rows:
        archive_type = row.archive_type or "UNKNOWN"

        # 成功数（通过 JOIN 获取 division_id）
        success_query = select(func.count(OcrSubtask.id)).join(
            OcrTask, OcrTask.id == OcrSubtask.task_id
        ).where(
            OcrSubtask.archive_type == archive_type,
            cast(OcrSubtask.status, String) == "COMPLETED",
        )
        if division_ids is not None and len(division_ids) > 0:
            success_query = success_query.where(OcrTask.division_id.in_(division_ids))
        success_result = await session.execute(success_query)
        success_count = success_result.scalar() or 0

        # 失败数（通过 JOIN 获取 division_id）
        failed_query = select(func.count(OcrSubtask.id)).join(
            OcrTask, OcrTask.id == OcrSubtask.task_id
        ).where(
            OcrSubtask.archive_type == archive_type,
            cast(OcrSubtask.status, String) == "FAILED",
        )
        if division_ids is not None and len(division_ids) > 0:
            failed_query = failed_query.where(OcrTask.division_id.in_(division_ids))
        failed_result = await session.execute(failed_query)
        failed_count = failed_result.scalar() or 0

        total_count = row.total_count
        success_rate = (success_count / total_count * 100) if total_count > 0 else 0.0

        stats_data.append({
            "archive_type": archive_type,
            "total_count": total_count,
            "success_count": success_count,
            "failed_count": failed_count,
            "success_rate": round(success_rate, 2),
        })

    return stats_data


# ===== 预警规则 CRUD =====


async def create_alert_rule(
    session: AsyncSession,
    rule_data: dict[str, Any],
) -> AlertRule:
    """创建预警规则"""
    rule = AlertRule(**rule_data)
    session.add(rule)
    await session.flush()
    await session.refresh(rule)
    return rule


async def get_alert_rule(
    session: AsyncSession,
    rule_id: int,
) -> AlertRule | None:
    """获取预警规则详情"""
    result = await session.execute(
        model_select(AlertRule).where(
            AlertRule.id == rule_id,
            AlertRule.is_deleted == False,
        )
    )
    return result.scalar_one_or_none()


async def get_alert_rules(
    session: AsyncSession,
    division_id: int | None = None,
    enabled: bool | None = None,
) -> list[AlertRule]:
    """获取预警规则列表"""
    query = model_select(AlertRule).where(AlertRule.is_deleted == False)

    if division_id is not None:
        query = query.where(
            (AlertRule.division_id == division_id) | (AlertRule.division_id.is_(None))
        )

    if enabled is not None:
        query = query.where(AlertRule.enabled == enabled)

    query = query.order_by(AlertRule.id.desc())
    result = await session.execute(query)
    return list(result.scalars().all())


async def update_alert_rule(
    session: AsyncSession,
    rule_id: int,
    rule_data: dict[str, Any],
) -> AlertRule | None:
    """更新预警规则"""
    rule = await get_alert_rule(session, rule_id)
    if not rule:
        return None

    for key, value in rule_data.items():
        if value is not None:
            setattr(rule, key, value)

    session.add(rule)
    await session.flush()
    await session.refresh(rule)
    return rule


async def delete_alert_rule(
    session: AsyncSession,
    rule_id: int,
) -> bool:
    """软删除预警规则"""
    rule = await get_alert_rule(session, rule_id)
    if not rule:
        return False

    rule.enabled = False
    rule.is_deleted = True
    rule.deleted_at = get_datetime_utc()
    session.add(rule)
    await session.flush()
    return True


# ===== 预警记录 CRUD =====


async def create_alert_record(
    session: AsyncSession,
    record_data: dict[str, Any],
) -> AlertRecord:
    """创建预警记录"""
    record = AlertRecord(**record_data)
    session.add(record)
    await session.flush()
    await session.refresh(record)
    return record


async def get_alert_record(
    session: AsyncSession,
    record_id: int,
) -> AlertRecord | None:
    """获取预警记录详情"""
    result = await session.execute(
        model_select(AlertRecord).where(AlertRecord.id == record_id)
    )
    return result.scalar_one_or_none()


async def get_alert_records(
    session: AsyncSession,
    division_id: int | None = None,
    is_resolved: bool | None = None,
    alert_type: str | None = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[AlertRecord], int]:
    """获取预警记录列表（分页）"""
    query = model_select(AlertRecord)

    if division_id is not None:
        query = query.where(
            (AlertRecord.division_id == division_id) | (AlertRecord.division_id.is_(None))
        )

    if is_resolved is not None:
        query = query.where(AlertRecord.is_resolved == is_resolved)

    if alert_type:
        query = query.where(AlertRecord.alert_type == alert_type)

    # 获取总数
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await session.execute(count_query)
    total = count_result.scalar() or 0

    # 分页
    query = query.order_by(AlertRecord.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await session.execute(query)
    records = list(result.scalars().all())

    return records, total


async def resolve_alert_record(
    session: AsyncSession,
    record_id: int,
    resolved_by: int | None = None,
) -> AlertRecord | None:
    """标记预警记录为已解决"""
    record = await get_alert_record(session, record_id)
    if not record:
        return None

    record.is_resolved = True
    record.resolved_at = datetime.utcnow()
    if resolved_by:
        record.resolved_by = resolved_by

    session.add(record)
    await session.flush()
    await session.refresh(record)
    return record


# ===== 提示词模板 CRUD =====


async def create_prompt_template(
    session: AsyncSession,
    prompt_template_data: dict[str, Any],
) -> PromptTemplate:
    """创建提示词模板"""
    from app.models import PromptTemplateCategory

    # 处理 category 字段
    if "category" in prompt_template_data and isinstance(prompt_template_data["category"], str):
        prompt_template_data["category"] = PromptTemplateCategory(prompt_template_data["category"])

    prompt_template = PromptTemplate(**prompt_template_data)
    session.add(prompt_template)
    await session.flush()
    await session.refresh(prompt_template)
    return prompt_template


async def get_prompt_template(
    session: AsyncSession,
    prompt_template_id: int,
) -> PromptTemplate | None:
    """获取提示词模板详情"""
    result = await session.execute(
        model_select(PromptTemplate).where(
            PromptTemplate.id == prompt_template_id,
            PromptTemplate.is_active == True,
            PromptTemplate.is_deleted == False,
        )
    )
    return result.scalar_one_or_none()


async def get_prompt_templates(
    session: AsyncSession,
    skip: int = 0,
    limit: int = 20,
    category: str | None = None,
    search: str | None = None,
    division_ids: list[int] | None = None,
) -> tuple[list[PromptTemplate], int]:
    """获取提示词模板列表

    Args:
        session: 数据库会话
        skip: 跳过记录数
        limit: 返回记录数
        category: 按分类筛选
        search: 搜索名称或描述
        division_ids: 按区县ID列表筛选（数据访问隔离）
    """
    from app.models import PromptTemplateCategory

    query = model_select(PromptTemplate).where(
        PromptTemplate.is_active == True,
        PromptTemplate.is_deleted == False,
    )

    # 数据访问隔离：按区县过滤
    if division_ids is not None and len(division_ids) > 0:
        query = query.where(
            (PromptTemplate.division_id.in_(division_ids)) |
            (PromptTemplate.division_id.is_(None))
        )
    elif division_ids is not None and len(division_ids) == 0:
        return [], 0

    if category:
        query = query.where(PromptTemplate.category == PromptTemplateCategory(category))

    if search:
        search_pattern = f"%{search}%"
        query = query.where(
            (PromptTemplate.name.ilike(search_pattern)) |
            (PromptTemplate.description.ilike(search_pattern))
        )

    # 计数
    count_result = await session.execute(
        select(func.count()).select_from(query.subquery())
    )
    total = count_result.scalar() or 0

    # 分页
    query = query.offset(skip).limit(limit).order_by(PromptTemplate.created_at.desc())
    result = await session.execute(query)
    prompt_templates = result.scalars().all()

    return list(prompt_templates), total


async def update_prompt_template(
    session: AsyncSession,
    prompt_template_id: int,
    prompt_template_data: dict[str, Any],
) -> PromptTemplate | None:
    """更新提示词模板"""
    from app.models import PromptTemplateCategory

    prompt_template = await get_prompt_template(session, prompt_template_id)
    if not prompt_template:
        return None

    # 处理 category 字段
    if "category" in prompt_template_data and isinstance(prompt_template_data["category"], str):
        prompt_template_data["category"] = PromptTemplateCategory(prompt_template_data["category"])

    for key, value in prompt_template_data.items():
        if value is not None:
            setattr(prompt_template, key, value)

    session.add(prompt_template)
    await session.flush()
    await session.refresh(prompt_template)
    return prompt_template


async def delete_prompt_template(
    session: AsyncSession,
    prompt_template_id: int,
) -> bool:
    """软删除提示词模板"""
    prompt_template = await get_prompt_template(session, prompt_template_id)
    if not prompt_template:
        return False

    prompt_template.is_active = False
    prompt_template.is_deleted = True
    prompt_template.deleted_at = get_datetime_utc()
    session.add(prompt_template)
    await session.flush()
    return True


# ===== 模板历史记录 CRUD =====


async def create_template_history(
    session: AsyncSession,
    template_id: int,
    action: TemplateHistoryAction,
    operator_id: int | None = None,
    detail: str | None = None,
    version: str | None = None,
) -> OcrTemplateHistory:
    """创建模板历史记录"""
    template = await get_template(session, template_id)
    division_id = template.division_id if template and template.division_id is not None else 0
    history = OcrTemplateHistory(
        template_id=template_id,
        action=action,
        operator_id=operator_id,
        detail=detail,
        version=version,
        division_id=division_id,
    )
    session.add(history)
    await session.flush()
    await session.refresh(history)
    return history


async def get_template_history(
    session: AsyncSession,
    template_id: int,
    skip: int = 0,
    limit: int = 50,
) -> tuple[list[OcrTemplateHistory], int]:
    """获取模板的历史记录

    Args:
        session: 数据库会话
        template_id: 模板ID
        skip: 跳过记录数
        limit: 返回记录数
    """
    query = model_select(OcrTemplateHistory).where(
        OcrTemplateHistory.template_id == template_id
    )

    # 计数
    count_result = await session.execute(
        select(func.count()).select_from(query.subquery())
    )
    total = count_result.scalar() or 0

    # 分页
    query = query.offset(skip).limit(limit).order_by(OcrTemplateHistory.created_at.desc())
    result = await session.execute(query)
    histories = result.scalars().all()

    return list(histories), total


async def create_ocr_lookup_rule(
    session: AsyncSession,
    rule_data: dict[str, Any],
) -> OcrLookupRule:
    rule = OcrLookupRule(**rule_data)
    session.add(rule)
    await session.flush()
    await session.refresh(rule)
    return rule


async def get_ocr_lookup_rule(
    session: AsyncSession,
    rule_id: int,
) -> OcrLookupRule | None:
    result = await session.execute(
        model_select(OcrLookupRule).where(
            OcrLookupRule.id == rule_id,
            OcrLookupRule.is_deleted == False,
        )
    )
    return result.scalar_one_or_none()


async def get_ocr_lookup_rules(
    session: AsyncSession,
    skip: int = 0,
    limit: int = 20,
    field_scope: str | None = None,
    archive_type: str | None = None,
    division_ids: list[int] | None = None,
) -> tuple[list[OcrLookupRule], int]:
    query = model_select(OcrLookupRule).where(OcrLookupRule.is_deleted == False)
    if field_scope:
        query = query.where(OcrLookupRule.field_scope == field_scope)
    if archive_type:
        query = query.where(
            (OcrLookupRule.archive_type == archive_type)
            | (OcrLookupRule.archive_type.is_(None))
        )
    if division_ids is not None and len(division_ids) > 0:
        query = query.where(
            (OcrLookupRule.division_id.in_(division_ids))
            | (OcrLookupRule.division_id.is_(None))
        )
    elif division_ids == []:
        return [], 0

    count_result = await session.execute(select(func.count()).select_from(query.subquery()))
    total = count_result.scalar() or 0

    result = await session.execute(
        query.order_by(
            OcrLookupRule.priority.asc(),
            OcrLookupRule.id.asc(),
        ).offset(skip).limit(limit)
    )
    return list(result.scalars().all()), total


async def update_ocr_lookup_rule(
    session: AsyncSession,
    rule_id: int,
    rule_data: dict[str, Any],
) -> OcrLookupRule | None:
    rule = await get_ocr_lookup_rule(session, rule_id)
    if not rule:
        return None
    for key, value in rule_data.items():
        setattr(rule, key, value)
    rule.updated_at = get_datetime_utc()
    await session.flush()
    await session.refresh(rule)
    return rule


async def get_active_lookup_rules_for_result(
    session: AsyncSession,
    ocr_result: OcrResult,
) -> list[OcrLookupRule]:
    result = await session.execute(
        model_select(OcrLookupRule).where(
            OcrLookupRule.is_deleted == False,
            OcrLookupRule.is_active == True,
            (OcrLookupRule.division_id == ocr_result.division_id)
            | (OcrLookupRule.division_id.is_(None)),
            (OcrLookupRule.archive_type == ocr_result.archive_type)
            | (OcrLookupRule.archive_type.is_(None)),
        )
    )
    rules = list(result.scalars().all())
    rules.sort(key=lambda rule: _lookup_match_rank(rule, ocr_result.division_id, ocr_result.archive_type))
    return rules


# ===== OCR 结果字段 CRUD =====


async def create_ocr_result_fields(
    session: AsyncSession,
    ocr_result_id: int,
    fields_data: list[dict[str, Any]],
) -> list[OcrResultField]:
    """
    批量创建 OCR 结果字段

    Args:
        session: 数据库会话
        ocr_result_id: OCR 结果 ID
        fields_data: 字段数据列表

    Returns:
        创建的字段列表
    """
    result_fields = []
    result_division_id = 0
    result_row = await session.execute(
        model_select(OcrResult).where(OcrResult.id == ocr_result_id)
    )
    ocr_result = result_row.scalar_one_or_none()
    if ocr_result:
        result_division_id = ocr_result.division_id
    for field_data in fields_data:
        bbox_x1, bbox_y1, bbox_x2, bbox_y2 = _field_bbox_parts(field_data.get("field_bbox"))
        field_type_class = field_data.get("field_type_class")
        if field_type_class is not None:
            from app.services.field_classification import get_field_type_name

            field_type_name = field_data.get("field_type_name") or get_field_type_name(field_type_class)
        else:
            field_type_name = field_data.get("field_type_name")
        field_page = field_data.get("field_page")
        field = OcrResultField(
            ocr_result_id=ocr_result_id,
            field_key=field_data.get("normalized_key") or field_data.get("field_key", ""),
            field_category=field_data.get("field_category", "SCALAR"),
            field_path=field_data.get("field_path"),
            source_name=field_data.get("source_name"),
            field_order=field_data.get("field_order", 0),
            field_type=field_data.get("field_type", "scalar"),
            # 新增字段（来自 bdc_ocr_v1.7）
            field_type_class=field_type_class,
            is_select=field_data.get("is_select", 0),
            division_id=field_data.get("division_id", result_division_id),
            field_value=field_data.get("field_value"),
            field_value_result=field_data.get("field_value_result"),
            field_confidence=field_data.get("field_confidence"),
            field_bbox=field_data.get("field_bbox"),
            field_page=field_page,
            business_id=field_data.get("business_id") or (ocr_result.business_id if ocr_result else None),
            bizid=field_data.get("bizid") or (ocr_result.bizid if ocr_result else None),
            img_type=field_data.get("img_type") or (ocr_result.img_type if ocr_result else None),
            img_type_name=field_data.get("img_type_name"),
            imgno=field_data.get("imgno") or (ocr_result.imgno if ocr_result else None),
            dyid=field_data.get("dyid") or (ocr_result.dyid if ocr_result else None),
            img_batch=field_data.get("img_batch") or (ocr_result.img_batch if ocr_result else 1),
            img_order=field_data.get("img_order", 1),
            img_uuids=field_data.get("img_uuids") or (ocr_result.img_uuids if ocr_result else None),
            img_file_name=field_data.get("img_file_name"),
            img_width=field_data.get("img_width", 0),
            img_height=field_data.get("img_height", 0),
            bbox_x1=field_data.get("bbox_x1", bbox_x1),
            bbox_y1=field_data.get("bbox_y1", bbox_y1),
            bbox_x2=field_data.get("bbox_x2", bbox_x2),
            bbox_y2=field_data.get("bbox_y2", bbox_y2),
            page=field_data.get("page") or field_page or 1,
            field_type_name=field_type_name,
            ori_field_value=field_data.get("ori_field_value"),
            check_status=field_data.get(
                "check_status",
                _review_status_to_check_status(field_data.get("review_status")),
            ),
            check_remark=field_data.get("check_remark") or field_data.get("review_note"),
            sync_status=field_data.get("sync_status", 0),
            is_processed=field_data.get("is_processed", 0),
            is_same=field_data.get("is_same", 0),
            datasource=field_data.get("datasource") or (ocr_result.datasource if ocr_result else None),
            batch_no=field_data.get("batch_no") or (ocr_result.batch_no if ocr_result else None),
            parent_key=field_data.get("parent_key"),
            line_index=field_data.get("line_index", 0),
            audit_status=field_data.get("audit_status", "pending"),
            audit_decision=field_data.get("audit_decision"),
            field_corrected_value=field_data.get("field_corrected_value"),
            audited_by=field_data.get("audited_by"),
            audited_at=field_data.get("audited_at"),
            audit_comment=field_data.get("audit_comment"),
            review_status=field_data.get("review_status", "pending"),
            review_result=field_data.get("review_result"),
            issue_category=field_data.get("issue_category"),
            issue_subcategory=field_data.get("issue_subcategory"),
            review_note=field_data.get("review_note"),
            reviewed_by=field_data.get("reviewed_by"),
            reviewed_at=field_data.get("reviewed_at"),
        )
        session.add(field)
        result_fields.append(field)

    await session.flush()
    return result_fields


async def get_ocr_result_fields(
    session: AsyncSession,
    ocr_result_id: int,
) -> list[OcrResultField]:
    """获取 OCR 结果的所有字段"""
    result = await session.execute(
        model_select(OcrResultField).where(OcrResultField.ocr_result_id == ocr_result_id)
    )
    return list(result.scalars().all())


async def update_ocr_result_field_audit(
    session: AsyncSession,
    field_id: int,
    audit_status: str,
    audit_decision: str | None = None,
    field_corrected_value: str | None = None,
    audited_by: int | None = None,
    audit_comment: str | None = None,
    review_status: str | None = None,
    review_result: str | None = None,
    issue_category: str | None = None,
    issue_subcategory: str | None = None,
    review_note: str | None = None,
    reviewed_by: int | None = None,
) -> OcrResultField | None:
    """更新字段的审核状态"""
    result = await session.execute(
        model_select(OcrResultField).where(OcrResultField.id == field_id)
    )
    field = result.scalar_one_or_none()
    if not field:
        return None

    field.audit_status = audit_status
    if audit_decision is not None:
        field.audit_decision = audit_decision
    if field_corrected_value is not None:
        field.field_corrected_value = field_corrected_value
    if audited_by is not None:
        field.audited_by = audited_by
    if audit_comment is not None:
        field.audit_comment = audit_comment
    field.audited_at = get_datetime_utc()
    if review_status is not None:
        field.review_status = review_status
        field.check_status = _review_status_to_check_status(review_status)
    if review_result is not None:
        field.review_result = review_result
    if issue_category is not None:
        field.issue_category = issue_category
    if issue_subcategory is not None:
        field.issue_subcategory = issue_subcategory
    if review_note is not None:
        field.review_note = review_note
        field.check_remark = review_note
    if reviewed_by is not None:
        field.reviewed_by = reviewed_by
    field.reviewed_at = get_datetime_utc()

    await session.flush()
    await session.refresh(field)
    return field


# ===== OCR 结果合并 CRUD =====


async def create_ocr_result_unions(
    session: AsyncSession,
    ocr_result_id: int,
    union_data: list[dict[str, Any]],
) -> list[OcrResultUnion]:
    """
    批量创建 OCR 结果合并

    Args:
        session: 数据库会话
        ocr_result_id: OCR 结果 ID
        union_data: 合并数据列表

    Returns:
        创建的合并结果列表
    """
    unions = []
    result_row = await session.execute(
        model_select(OcrResult).where(OcrResult.id == ocr_result_id)
    )
    ocr_result = result_row.scalar_one_or_none()
    for data in union_data:
        union = OcrResultUnion(
            ocr_result_id=ocr_result_id,
            business_id=data.get("business_id", ""),
            business_type=data.get("business_type"),
            division_id=data.get("division_id", 0),
            archive_id=data.get("archive_id"),
            archive_type=data.get("archive_type"),
            ocr_template_id=data.get("ocr_template_id"),
            business_field_id=data.get("business_field_id", ""),
            business_field_name=data.get("business_field_name", ""),
            field_value=data.get("field_value"),
            field_confidence=data.get("field_confidence"),
            source_field_key=data.get("source_field_key"),
            source_values=data.get("source_values"),
            ori_field_value=data.get("ori_field_value"),
            is_same=data.get("is_same", 0),
            sync_status=data.get("sync_status", 0),
            sync_fail_reason=data.get("sync_fail_reason"),
            selected_field_id=data.get("selected_field_id"),
            img_type=data.get("img_type") or (ocr_result.img_type if ocr_result else None),
            imgno=data.get("imgno") or (ocr_result.imgno if ocr_result else None),
            dyid=data.get("dyid") or (ocr_result.dyid if ocr_result else None),
            audit_status=data.get("audit_status", "pending"),
            audited_by=data.get("audited_by"),
            audited_at=data.get("audited_at"),
            field_corrected_value=data.get("field_corrected_value"),
            audit_comment=data.get("audit_comment"),
            review_status=data.get("review_status", "pending"),
            review_result=data.get("review_result"),
            issue_category=data.get("issue_category"),
            issue_subcategory=data.get("issue_subcategory"),
            review_note=data.get("review_note"),
            reviewed_by=data.get("reviewed_by"),
            reviewed_at=data.get("reviewed_at"),
        )
        session.add(union)
        unions.append(union)

    await session.flush()
    return unions


async def get_ocr_result_unions(
    session: AsyncSession,
    ocr_result_id: int,
) -> list[OcrResultUnion]:
    """获取 OCR 结果的所有合并字段"""
    result = await session.execute(
        model_select(OcrResultUnion).where(OcrResultUnion.ocr_result_id == ocr_result_id)
    )
    return list(result.scalars().all())


async def update_ocr_result_union_audit(
    session: AsyncSession,
    union_id: int,
    audit_status: str,
    field_corrected_value: str | None = None,
    audited_by: int | None = None,
    audit_comment: str | None = None,
    review_status: str | None = None,
    review_result: str | None = None,
    issue_category: str | None = None,
    issue_subcategory: str | None = None,
    review_note: str | None = None,
    reviewed_by: int | None = None,
) -> OcrResultUnion | None:
    """更新合并字段的审核状态"""
    result = await session.execute(
        model_select(OcrResultUnion).where(OcrResultUnion.id == union_id)
    )
    union = result.scalar_one_or_none()
    if not union:
        return None

    union.audit_status = audit_status
    if field_corrected_value is not None:
        union.field_corrected_value = field_corrected_value
    if audited_by is not None:
        union.audited_by = audited_by
    if audit_comment is not None:
        union.audit_comment = audit_comment
    union.audited_at = get_datetime_utc()
    if review_status is not None:
        union.review_status = review_status
    if review_result is not None:
        union.review_result = review_result
    if issue_category is not None:
        union.issue_category = issue_category
    if issue_subcategory is not None:
        union.issue_subcategory = issue_subcategory
    if review_note is not None:
        union.review_note = review_note
    if reviewed_by is not None:
        union.reviewed_by = reviewed_by
    union.reviewed_at = get_datetime_utc()

    await session.flush()
    await session.refresh(union)
    return union


async def _load_lookup_datasources(
    session: AsyncSession,
    rules: list[OcrLookupRule],
) -> dict[int, DataSource]:
    data_source_ids = sorted({rule.data_source_id for rule in rules})
    if not data_source_ids:
        return {}
    result = await session.execute(
        model_select(DataSource).where(DataSource.id.in_(data_source_ids))
    )
    return {row.id: row for row in result.scalars().all() if row.id is not None}


def _pick_lookup_rule(
    rules_by_scope: dict[str, list[OcrLookupRule]],
    scope: str,
    field_key: str | None,
    business_field_id: str | None,
) -> OcrLookupRule | None:
    candidates = rules_by_scope.get(scope, [])
    for rule in candidates:
        if scope == "field" and rule.field_key == field_key:
            return rule
        if scope == "union" and rule.business_field_id == business_field_id:
            return rule
    return None


async def _lookup_standard_value(
    datasource: DataSource,
    rule: OcrLookupRule,
    lookup_key: Any,
) -> Any:
    datasource_config = {
        "db_type": datasource.db_type,
        "host": datasource.host,
        "port": datasource.port,
        "database_name": datasource.database_name,
        "username": datasource.username,
        "password_enc": datasource.password_enc,
        "connection_url": datasource.connection_url,
    }
    table_name = _build_lookup_table_name(datasource, rule.lookup_table)
    if rule.key_type == "number" and lookup_key is not None and str(lookup_key).strip() != "":
        lookup_key = int(str(lookup_key))
    return await asyncio.to_thread(
        external_db_manager.lookup_one,
        datasource_config,
        table_name,
        rule.lookup_field,
        rule.lookup_key_column,
        lookup_key,
    )


async def retry_lookup_ocr_result(
    session: AsyncSession,
    ocr_result_id: int,
) -> tuple[OcrResult | None, dict[str, int]]:
    result = await session.execute(
        model_select(OcrResult).where(OcrResult.id == ocr_result_id)
    )
    ocr_result = result.scalar_one_or_none()
    if not ocr_result:
        return None, {"field_updated": 0, "union_updated": 0}
    if ocr_result.parse_status != "completed":
        ocr_result.lookup_status = LOOKUP_STATUS_FAILED
        ocr_result.lookup_error = "parse not completed"
        await session.flush()
        return ocr_result, {"field_updated": 0, "union_updated": 0}

    ocr_result.lookup_status = LOOKUP_STATUS_PROCESSING
    ocr_result.lookup_started_at = get_datetime_utc()
    ocr_result.lookup_completed_at = None
    ocr_result.lookup_error = None
    await session.flush()

    rules = await get_active_lookup_rules_for_result(session, ocr_result)
    if not rules:
        ocr_result.lookup_status = LOOKUP_STATUS_COMPLETED
        ocr_result.lookup_completed_at = get_datetime_utc()
        await session.flush()
        return ocr_result, {"field_updated": 0, "union_updated": 0}

    datasources = await _load_lookup_datasources(session, rules)
    rules_by_scope: dict[str, list[OcrLookupRule]] = defaultdict(list)
    for rule in rules:
        rules_by_scope[rule.field_scope].append(rule)

    fields = await get_ocr_result_fields(session, ocr_result_id)
    unions = await get_ocr_result_unions(session, ocr_result_id)
    updated = {"field_updated": 0, "union_updated": 0}

    try:
        for field in fields:
            rule = _pick_lookup_rule(rules_by_scope, "field", field.field_key, None)
            if not rule:
                continue
            datasource = datasources.get(rule.data_source_id)
            if not datasource or not datasource.is_active:
                raise ValueError(f"数据源不可用: {rule.data_source_id}")
            lookup_key = _resolve_lookup_key(field, rule.lookup_key_source, ocr_result)
            if lookup_key in (None, ""):
                continue
            ori_value = await _lookup_standard_value(datasource, rule, lookup_key)
            field.ori_field_value = None if ori_value is None else str(ori_value)
            field.is_same = _compare_lookup_value(
                rule.compare_type,
                field.field_value,
                field.ori_field_value,
                rule.compare_config,
            )
            field.is_processed = 1
            updated["field_updated"] += 1

        for union in unions:
            rule = _pick_lookup_rule(rules_by_scope, "union", None, union.business_field_id)
            if not rule:
                continue
            datasource = datasources.get(rule.data_source_id)
            if not datasource or not datasource.is_active:
                raise ValueError(f"数据源不可用: {rule.data_source_id}")
            lookup_key = _resolve_lookup_key(union, rule.lookup_key_source, ocr_result)
            if lookup_key in (None, ""):
                continue
            ori_value = await _lookup_standard_value(datasource, rule, lookup_key)
            union.ori_field_value = None if ori_value is None else str(ori_value)
            union.is_same = _compare_lookup_value(
                rule.compare_type,
                union.field_value,
                union.ori_field_value,
                rule.compare_config,
            )
            updated["union_updated"] += 1

        ocr_result.lookup_status = LOOKUP_STATUS_COMPLETED
        ocr_result.lookup_completed_at = get_datetime_utc()
        ocr_result.lookup_error = None
        await session.flush()
        return ocr_result, updated
    except Exception as exc:
        ocr_result.lookup_status = LOOKUP_STATUS_FAILED
        ocr_result.lookup_error = str(exc)
        ocr_result.lookup_completed_at = get_datetime_utc()
        await session.flush()
        logger.exception("Failed to lookup standard values for OCR result %s", ocr_result_id)
        return ocr_result, updated


async def batch_retry_lookup_ocr_results(
    session: AsyncSession,
    result_ids: list[int] | None = None,
    limit: int = 50,
    include_failed: bool = True,
) -> dict[str, int]:
    statuses = [LOOKUP_STATUS_PENDING]
    if include_failed:
        statuses.append(LOOKUP_STATUS_FAILED)

    query = model_select(OcrResult).where(
        OcrResult.parse_status == "completed",
        OcrResult.lookup_status.in_(statuses),
    )
    if result_ids:
        query = query.where(OcrResult.id.in_(result_ids))
    query = query.order_by(OcrResult.id.asc()).limit(limit)

    result = await session.execute(query)
    rows = list(result.scalars().all())
    summary = {"processed": 0, "field_updated": 0, "union_updated": 0, "failed": 0}
    for row in rows:
        _, stats = await retry_lookup_ocr_result(session, row.id)
        summary["processed"] += 1
        summary["field_updated"] += stats["field_updated"]
        summary["union_updated"] += stats["union_updated"]
        await session.refresh(row)
        if row.lookup_status == LOOKUP_STATUS_FAILED:
            summary["failed"] += 1
    return summary


# ===== 字段映射引擎集成 =====


async def parse_and_merge_ocr_result(
    session: AsyncSession,
    ocr_result_id: int,
    ocr_json: dict[str, Any],
    template_id: int | None = None,
) -> tuple[list[OcrResultField], list[OcrResultUnion]]:
    """
    解析 OCR JSON 并按优先级合并为业务字段

    Args:
        session: 数据库会话
        ocr_result_id: OCR 结果 ID
        ocr_json: OCR 返回的原始 JSON
        template_id: 模板 ID（用于获取字段映射配置）

    Returns:
        (fields, unions): 解析后的字段列表和合并后的业务字段列表
    """
    from app.services.field_mapping import parse_ocr_result_to_fields, merge_to_business_fields

    # 获取 OCR 结果以获取档案信息
    result = await session.execute(
        model_select(OcrResult).where(OcrResult.id == ocr_result_id)
    )
    ocr_result = result.scalar_one_or_none()
    if not ocr_result:
        return [], []
    ocr_result.parse_status = "processing"
    ocr_result.parse_error = None
    ocr_result.lookup_status = LOOKUP_STATUS_PENDING
    ocr_result.lookup_error = None
    ocr_result.lookup_started_at = None
    ocr_result.lookup_completed_at = None
    await session.execute(
        delete(OcrResultField).where(OcrResultField.ocr_result_id == ocr_result_id)
    )
    await session.execute(
        delete(OcrResultUnion).where(OcrResultUnion.ocr_result_id == ocr_result_id)
    )
    await session.flush()

    try:
        # 1. 解析 OCR JSON 为结构化字段（带字段名标准化和类型分类，来自 bdc_ocr_v1.7）
        parsed_fields = parse_ocr_result_to_fields(
            ocr_json,
            apply_normalization=True,
            archive_type=ocr_result.archive_type,
        )
        selected_keys: set[str] = set()
        for field in parsed_fields:
            selection_key = field.get("normalized_key") or field.get("field_key")
            if selection_key in selected_keys:
                field["is_select"] = 2
            else:
                field["is_select"] = 1
                selected_keys.add(selection_key)

        # 2. 如果有模板 ID，获取字段映射配置
        template_mappings = []
        if template_id:
            template = await get_template(session, template_id)
            if template:
                active_version = await get_active_template_version(session, template_id)
                if active_version:
                    fields = await get_template_version_fields(session, active_version.id)
                    for field in fields:
                        # 获取字段的映射配置
                        mapping_result = await session.execute(
                            model_select(TemplateFieldMapping).where(
                                TemplateFieldMapping.template_field_id == field.id
                            )
                        )
                        mappings = mapping_result.scalars().all()
                        source_fields = [
                            {
                                "source_field_key": m.source_field_key,
                                "priority": m.priority,
                                "parent_key": None,  # TODO: 从映射配置中获取
                            }
                            for m in mappings
                        ]
                        if source_fields:
                            template_mappings.append({
                                "business_field_id": field.business_field_id,
                                "business_field_name": field.business_field_name,
                                "source_fields": source_fields,
                            })

        # 3. 按优先级合并
        merged_fields = merge_to_business_fields(parsed_fields, template_mappings)

        # 4. 构建档案信息
        archive_info = {
            "business_id": ocr_result.business_id,
            "bizid": ocr_result.bizid,
            "business_type": ocr_result.business_type,
            "division_id": ocr_result.division_id,
            "archive_id": ocr_result.archive_id,
            "archive_type": ocr_result.archive_type,
            "img_type": ocr_result.img_type,
            "imgno": ocr_result.imgno,
            "dyid": ocr_result.dyid,
            "img_uuids": ocr_result.img_uuids,
            "img_batch": ocr_result.img_batch,
            "datasource": ocr_result.datasource,
            "batch_no": ocr_result.batch_no,
            "ocr_template_id": ocr_result.ocr_template_id,
        }

        # 5. 保存解析后的字段
        fields_to_save = []
        for pf in parsed_fields:
            fields_to_save.append({
                **pf,
                **archive_info,
            })
        result_fields = await create_ocr_result_fields(session, ocr_result_id, fields_to_save)

        # 6. 保存合并后的业务字段
        unions_to_save = []
        for mf in merged_fields:
            unions_to_save.append({
                **archive_info,
                **mf,
            })
        result_unions = await create_ocr_result_unions(session, ocr_result_id, unions_to_save)

        ocr_result.parse_status = "completed"
        ocr_result.is_processed = 1
        ocr_result.parse_error = None
        ocr_result.lookup_status = LOOKUP_STATUS_PENDING
        await session.flush()
        return result_fields, result_unions
    except Exception as exc:
        ocr_result.parse_status = "failed"
        ocr_result.is_processed = 2
        ocr_result.parse_error = str(exc)
        ocr_result.lookup_status = LOOKUP_STATUS_PENDING
        await session.flush()
        logger.exception("Failed to parse OCR result %s", ocr_result_id)
        return [], []


async def retry_parse_ocr_result(
    session: AsyncSession,
    ocr_result_id: int,
) -> tuple[OcrResult | None, int, int]:
    """
    重试解析 OCR 结果（parse_status=failed 的补偿入口）

    Returns:
        (ocr_result, fields_count, unions_count)
    """
    result = await session.execute(
        model_select(OcrResult).where(OcrResult.id == ocr_result_id)
    )
    ocr_result = result.scalar_one_or_none()
    if not ocr_result:
        return None, 0, 0

    template_id: int | None = None
    if ocr_result.subtask_id:
        subtask = await get_subtask(session, ocr_result.subtask_id)
        if subtask and subtask.template_version_id:
            version = await get_template_version(session, subtask.template_version_id)
            if version:
                template_id = version.template_id

    fields, unions = await parse_and_merge_ocr_result(
        session=session,
        ocr_result_id=ocr_result_id,
        ocr_json=ocr_result.ocr_result_json,
        template_id=template_id,
    )
    await session.refresh(ocr_result)
    return ocr_result, len(fields), len(unions)


async def get_batch_ocr_stats(
    session: AsyncSession,
    division_ids: list[int] | None = None,
) -> list[dict]:
    """
    按批次聚合 OCR 阶段统计数据

    Returns:
        每个有 OCR 任务的批次的统计字典列表
    """
    from sqlalchemy import case as sa_case, cast as sa_cast, String as sa_String

    # 任务级统计：用 cast 绕过 SQLAlchemy 对 enum 列的自动类型推断
    task_q = (
        select(
            OcrTask.batch_id,
            func.count(OcrTask.id).label("task_count"),
            func.sum(sa_case((sa_cast(OcrTask.status, sa_String) == TaskStatus.COMPLETED.value, 1), else_=0)).label("completed_count"),
        )
        .where(OcrTask.is_deleted == False, OcrTask.batch_id.isnot(None))
    )
    if division_ids:
        task_q = task_q.where(OcrTask.division_id.in_(division_ids))
    task_q = task_q.group_by(OcrTask.batch_id)

    task_results = await session.execute(task_q)
    task_rows = {row.batch_id: row for row in task_results}

    if not task_rows:
        return []

    batch_ids = list(task_rows.keys())

    # 子任务级统计
    subtask_q = (
        select(
            OcrTask.batch_id,
            func.count(OcrSubtask.id).label("subtask_total"),
            func.sum(sa_case((sa_cast(OcrSubtask.status, sa_String) == SubtaskStatus.COMPLETED.value, 1), else_=0)).label("subtask_completed"),
        )
        .join(OcrSubtask, OcrSubtask.task_id == OcrTask.id)
        .where(
            OcrTask.is_deleted == False,
            OcrSubtask.is_deleted == False,
            OcrTask.batch_id.in_(batch_ids),
        )
        .group_by(OcrTask.batch_id)
    )
    subtask_results = await session.execute(subtask_q)
    subtask_rows = {row.batch_id: row for row in subtask_results}

    # OCR 结果数
    result_q = (
        select(
            OcrTask.batch_id,
            func.count(OcrResult.id).label("result_count"),
        )
        .join(OcrSubtask, OcrSubtask.task_id == OcrTask.id)
        .join(OcrResult, OcrResult.subtask_id == OcrSubtask.id)
        .where(
            OcrTask.is_deleted == False,
            OcrSubtask.is_deleted == False,
            OcrTask.batch_id.in_(batch_ids),
        )
        .group_by(OcrTask.batch_id)
    )
    result_results = await session.execute(result_q)
    result_rows = {row.batch_id: row for row in result_results}

    stats = []
    for batch_id, task_row in task_rows.items():
        sub = subtask_rows.get(batch_id)
        res = result_rows.get(batch_id)
        stats.append({
            "batch_id": batch_id,
            "ocr_task_count": int(task_row.task_count or 0),
            "ocr_completed_count": int(task_row.completed_count or 0),
            "ocr_subtask_total": int(sub.subtask_total if sub else 0),
            "ocr_subtask_completed": int(sub.subtask_completed if sub else 0),
            "ocr_result_count": int(res.result_count if res else 0),
            "accuracy_rate": None,
        })

    return stats
