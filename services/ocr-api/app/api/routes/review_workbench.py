"""
OCR 审阅工作台 API 路由
"""

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import case, func, select

from app import crud
from app.api.deps import CurrentUserInfo, DBSession
from app.core.archive_client import archive_client
from app.models import (
    Archive,
    ArchiveType,
    OcrResult,
    OcrResultField,
    OcrSubtask,
    OcrTask,
    get_datetime_utc,
)
from app.schemas import (
    MessageResponse,
    PaginatedResponse,
    ReviewWorkbenchBatchUpdateRequest,
    ReviewWorkbenchBusinessResponse,
    ReviewWorkbenchFileResponse,
    ReviewWorkbenchFieldResponse,
    ReviewWorkbenchOptionsResponse,
    ReviewWorkbenchOptionResponse,
)

router = APIRouter(prefix="/dg/ocr/review-workbench", tags=["OCR Review Workbench"])


def _build_preview_url(file_id: int) -> str:
    return f"/api/v1/dg/archive/files/{file_id}/preview"


async def _get_batch_name_map() -> dict[int, str]:
    try:
        batches = await archive_client.get_archive_batches()
    except Exception:
        # Archive API 异常时降级为空映射，前端继续使用“批次{id}”
        return {}
    batch_name_map: dict[int, str] = {}
    for batch in batches:
        batch_id = batch.get("id")
        if batch_id is None:
            continue
        batch_name = batch.get("batch_name") or batch.get("batch_no") or f"批次 {batch_id}"
        batch_name_map[int(batch_id)] = str(batch_name)
    return batch_name_map


def _apply_division_scope(
    query,
    *,
    division_ids: list[int] | None,
    division_expr,
    requested_division_id: int | None = None,
):
    if requested_division_id is not None:
        if division_ids is not None:
            if not division_ids or requested_division_id not in division_ids:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="无权访问该区县数据",
                )
        return query.where(division_expr == requested_division_id)

    if division_ids is None:
        return query
    if not division_ids:
        return query.where(False)
    return query.where(division_expr.in_(division_ids))


def _base_review_query():
    field_stats_subq = (
        select(
            OcrResultField.ocr_result_id.label("ocr_result_id"),
            func.count(OcrResultField.id).label("total_fields"),
            func.sum(
                case((OcrResultField.review_status == "confirmed", 1), else_=0)
            ).label("confirmed_fields"),
            func.sum(
                case((OcrResultField.review_status == "rejected", 1), else_=0)
            ).label("rejected_fields"),
            func.sum(
                case((OcrResultField.review_status == "uncertain", 1), else_=0)
            ).label("uncertain_fields"),
            func.sum(
                case((OcrResultField.review_status == "pending", 1), else_=0)
            ).label("pending_fields"),
        )
        .group_by(OcrResultField.ocr_result_id)
        .subquery()
    )

    return field_stats_subq


def _build_workbench_item(
    *,
    result: OcrResult,
    task: OcrTask,
    subtask: OcrSubtask,
    batch_name: str,
    archive_info: dict | None,
    files: list[dict],
    field_stats: dict[str, int],
    fields: list[OcrResultField] | None = None,
) -> ReviewWorkbenchBusinessResponse:
    total_fields = int(field_stats.get("total_fields", 0) or 0)
    confirmed_fields = int(field_stats.get("confirmed_fields", 0) or 0)
    rejected_fields = int(field_stats.get("rejected_fields", 0) or 0)
    uncertain_fields = int(field_stats.get("uncertain_fields", 0) or 0)
    pending_fields = int(field_stats.get("pending_fields", 0) or 0)

    if total_fields == 0:
        workflow_state = "pending"
    elif pending_fields == 0:
        workflow_state = "submitted"
    else:
        workflow_state = "reviewing"

    archive_code = None
    archive_title = None
    archive_batch_id = task.batch_id
    owner = result.business_id
    page_count = len(files)
    if archive_info:
        archive_code = archive_info.get("archive_code")
        archive_title = archive_info.get("archive_title")
        archive_batch_id = archive_info.get("batch_id") or archive_batch_id
        owner = archive_title or archive_code or owner
        page_count = int(archive_info.get("page_count") or page_count or 0)

    file_previews = [
        ReviewWorkbenchFileResponse(
            file_id=int(file["id"]),
            file_name=str(file.get("file_name") or f"page-{file.get('page_number', 1)}"),
            file_path=file.get("file_path"),
            preview_url=_build_preview_url(int(file["id"])),
            page_number=int(file.get("page_number") or 1),
        )
        for file in files
        if file.get("id") is not None
    ]

    review_fields = [
        ReviewWorkbenchFieldResponse.model_validate(field)
        for field in sorted(
            fields or [],
            key=lambda item: (
                item.field_order,
                item.field_page or 0,
                item.line_index,
                item.field_key,
                item.id,
            ),
        )
    ]

    review_rate = 0.0
    if total_fields > 0:
        review_rate = round(
            ((confirmed_fields + rejected_fields + uncertain_fields) / total_fields) * 100,
            2,
        )

    return ReviewWorkbenchBusinessResponse(
        result_id=result.id,
        task_id=task.id,
        subtask_id=subtask.id,
        batch_id=archive_batch_id,
        batch_name=batch_name,
        archive_type=result.archive_type,
        business_id=result.business_id,
        business_no=result.business_id,
        archive_id=result.archive_id,
        archive_code=archive_code or result.archive_code,
        archive_title=archive_title,
        owner=owner,
        pages=page_count,
        workflow_state=workflow_state,
        total_fields=total_fields,
        confirmed_fields=confirmed_fields,
        rejected_fields=rejected_fields,
        uncertain_fields=uncertain_fields,
        pending_fields=pending_fields,
        review_rate=review_rate,
        raw_json=result.ocr_result_json,
        file_previews=file_previews,
        fields=review_fields,
    )


async def _load_review_items(
    session: DBSession,
    *,
    batch_id: int | None = None,
    archive_type: str | None = None,
    division_ids: list[int] | None = None,
    division_id: int | None = None,
    skip: int = 0,
    limit: int = 20,
    include_fields: bool = False,
) -> tuple[list[ReviewWorkbenchBusinessResponse], int]:
    field_stats_subq = _base_review_query()

    query = (
        select(
            OcrResult,
            OcrSubtask,
            OcrTask,
            Archive.batch_id.label("archive_batch_id"),
            func.coalesce(field_stats_subq.c.total_fields, 0).label("total_fields"),
            func.coalesce(field_stats_subq.c.confirmed_fields, 0).label("confirmed_fields"),
            func.coalesce(field_stats_subq.c.rejected_fields, 0).label("rejected_fields"),
            func.coalesce(field_stats_subq.c.uncertain_fields, 0).label("uncertain_fields"),
            func.coalesce(field_stats_subq.c.pending_fields, 0).label("pending_fields"),
        )
        .join(OcrSubtask, OcrResult.subtask_id == OcrSubtask.id)
        .join(OcrTask, OcrSubtask.task_id == OcrTask.id)
        .outerjoin(Archive, OcrResult.archive_id == Archive.id)
        .outerjoin(field_stats_subq, field_stats_subq.c.ocr_result_id == OcrResult.id)
        .where(OcrResult.archive_id.is_not(None))
    )

    query = _apply_division_scope(
        query,
        division_ids=division_ids,
        division_expr=func.coalesce(Archive.division_id, OcrTask.division_id),
        requested_division_id=division_id,
    )
    if batch_id is not None:
        query = query.where(Archive.batch_id == batch_id)
    if archive_type:
        query = query.where(OcrResult.archive_type == archive_type)

    count_query = select(func.count()).select_from(query.subquery())
    count_result = await session.execute(count_query)
    total = count_result.scalar() or 0

    query = query.order_by(OcrTask.created_at.desc(), OcrResult.id.desc()).offset(skip).limit(limit)
    result = await session.execute(query)
    rows = result.all()

    archive_ids = [row[0].archive_id for row in rows if row[0].archive_id is not None]
    archive_map: dict[int, dict] = {}
    if archive_ids:
        archive_map = await archive_client.get_archives_with_files_batch(
            [int(aid) for aid in archive_ids if aid is not None]
        )

    batch_name_map = await _get_batch_name_map()

    items: list[ReviewWorkbenchBusinessResponse] = []
    for row in rows:
        ocr_result: OcrResult = row[0]
        subtask: OcrSubtask = row[1]
        task: OcrTask = row[2]
        archive_batch_id = row[3]
        field_stats = {
            "total_fields": int(row[4] or 0),
            "confirmed_fields": int(row[5] or 0),
            "rejected_fields": int(row[6] or 0),
            "uncertain_fields": int(row[7] or 0),
            "pending_fields": int(row[8] or 0),
        }
        archive_payload = archive_map.get(ocr_result.archive_id or -1, {})
        archive_info = archive_payload.get("archive")
        files = archive_payload.get("files", [])
        fields = None
        if include_fields:
            fields = await crud.get_ocr_result_fields(session, ocr_result.id)

        items.append(
            _build_workbench_item(
                result=ocr_result,
                task=task,
                subtask=subtask,
                batch_name=batch_name_map.get(
                    int(archive_batch_id or task.batch_id or -1),
                    f"批次 {archive_batch_id or task.batch_id or '-'}",
                ),
                archive_info=archive_info,
                files=files,
                field_stats=field_stats,
                fields=fields,
            )
        )

    return items, total


@router.get("/options", response_model=ReviewWorkbenchOptionsResponse)
async def get_review_workbench_options(
    session: DBSession,
    user_info: CurrentUserInfo,
    batch_id: int | None = None,
    division_id: int | None = None,
) -> ReviewWorkbenchOptionsResponse:
    """获取审阅工作台筛选项"""
    division_ids = user_info.get("division_ids")
    field_stats_subq = _base_review_query()

    base_query = (
        select(
            Archive.batch_id.label("archive_batch_id"),
            OcrResult.archive_type,
            func.count(OcrResult.id).label("total_count"),
            func.sum(
                case(
                    (
                        func.coalesce(field_stats_subq.c.total_fields, 0) > 0,
                        case(
                            (
                                func.coalesce(field_stats_subq.c.pending_fields, 0) == 0,
                                1,
                            ),
                            else_=0,
                        ),
                ),
                else_=0,
            )
        ).label("completed_count"),
        )
        .select_from(OcrResult)
        .join(OcrSubtask, OcrResult.subtask_id == OcrSubtask.id)
        .join(OcrTask, OcrSubtask.task_id == OcrTask.id)
        .outerjoin(Archive, OcrResult.archive_id == Archive.id)
        .outerjoin(field_stats_subq, field_stats_subq.c.ocr_result_id == OcrResult.id)
        .where(OcrResult.archive_id.is_not(None))
    )
    base_query = _apply_division_scope(
        base_query,
        division_ids=division_ids,
        division_expr=func.coalesce(Archive.division_id, OcrTask.division_id),
        requested_division_id=division_id,
    )
    base_query = base_query.group_by(Archive.batch_id, OcrResult.archive_type)

    result = await session.execute(base_query)
    rows = result.all()

    batch_name_map = await _get_batch_name_map()

    batch_options_map: dict[int, ReviewWorkbenchOptionResponse] = {}
    archive_type_stats_map: dict[str, tuple[int, int]] = {}

    for row in rows:
        row_batch_id = row.archive_batch_id
        archive_type = row.archive_type or "UNKNOWN"
        total_count = int(row.total_count or 0)
        completed_count = int(row.completed_count or 0)

        if row_batch_id is not None:
            batch_label = batch_name_map.get(int(row_batch_id), f"批次 {row_batch_id}")
            existing = batch_options_map.get(int(row_batch_id))
            if existing:
                existing.total_count += total_count
                existing.completed_count += completed_count
            else:
                batch_options_map[int(row_batch_id)] = ReviewWorkbenchOptionResponse(
                    value=int(row_batch_id),
                    label=batch_label,
                    total_count=total_count,
                    completed_count=completed_count,
                )

        existing_stats = archive_type_stats_map.get(archive_type)
        if existing_stats:
            archive_type_stats_map[archive_type] = (
                existing_stats[0] + total_count,
                existing_stats[1] + completed_count,
            )
        else:
            archive_type_stats_map[archive_type] = (total_count, completed_count)

    batch_options = sorted(batch_options_map.values(), key=lambda item: int(item.value))

    filtered_archive_type_stats_map = archive_type_stats_map
    if batch_id is not None:
        filtered_archive_type_stats_map = {}
        for row in rows:
            if row.archive_batch_id != batch_id:
                continue
            archive_type = row.archive_type or "UNKNOWN"
            total_count = int(row.total_count or 0)
            completed_count = int(row.completed_count or 0)
            existing_stats = filtered_archive_type_stats_map.get(archive_type)
            if existing_stats:
                filtered_archive_type_stats_map[archive_type] = (
                    existing_stats[0] + total_count,
                    existing_stats[1] + completed_count,
                )
            else:
                filtered_archive_type_stats_map[archive_type] = (
                    total_count,
                    completed_count,
                )

    archive_type_query = select(ArchiveType).where(ArchiveType.is_active == True)  # noqa: E712
    if division_ids is not None:
        if not division_ids:
            archive_type_query = archive_type_query.where(ArchiveType.is_public == True)  # noqa: E712
        else:
            archive_type_query = archive_type_query.where(
                (ArchiveType.division_id.in_(division_ids)) | (ArchiveType.is_public == True)  # noqa: E712
            )
    archive_type_query = archive_type_query.order_by(ArchiveType.sort_order.asc(), ArchiveType.id.asc())
    archive_type_result = await session.execute(archive_type_query)
    archive_types = archive_type_result.scalars().all()

    archive_type_options = [
        ReviewWorkbenchOptionResponse(
            value=item.type_code,
            label=item.type_name,
            total_count=filtered_archive_type_stats_map.get(item.type_code, (0, 0))[0],
            completed_count=filtered_archive_type_stats_map.get(item.type_code, (0, 0))[1],
        )
        for item in archive_types
    ]

    known_archive_type_codes = {item.type_code for item in archive_types}
    for archive_type_code, stats in filtered_archive_type_stats_map.items():
        if archive_type_code in known_archive_type_codes:
            continue
        archive_type_options.append(
            ReviewWorkbenchOptionResponse(
                value=archive_type_code,
                label=archive_type_code,
                total_count=stats[0],
                completed_count=stats[1],
            )
        )

    archive_type_options = sorted(
        archive_type_options,
        key=lambda item: (item.total_count == 0, item.label),
    )
    if batch_id is not None:
        archive_type_options = [
            item for item in archive_type_options if item.total_count > 0
        ]

    return ReviewWorkbenchOptionsResponse(
        batch_options=batch_options,
        archive_type_options=archive_type_options,
    )


@router.get("/businesses", response_model=PaginatedResponse)
async def list_review_workbench_businesses(
    session: DBSession,
    user_info: CurrentUserInfo,
    batch_id: int | None = None,
    archive_type: str | None = None,
    division_id: int | None = None,
    page: int = 1,
    page_size: int = 20,
) -> PaginatedResponse:
    """获取审阅业务列表"""
    skip = (page - 1) * page_size
    items, total = await _load_review_items(
        session,
        batch_id=batch_id,
        archive_type=archive_type,
        division_ids=user_info.get("division_ids"),
        division_id=division_id,
        skip=skip,
        limit=page_size,
        include_fields=False,
    )

    return PaginatedResponse(
        success=True,
        data=[item.model_dump() for item in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if total > 0 else 0,
    )


@router.get("/businesses/{result_id}", response_model=ReviewWorkbenchBusinessResponse)
async def get_review_workbench_business(
    session: DBSession,
    user_info: CurrentUserInfo,
    result_id: int,
    division_id: int | None = None,
) -> ReviewWorkbenchBusinessResponse:
    """获取单笔业务审阅详情"""
    query = (
        select(OcrResult, OcrSubtask, OcrTask, Archive.division_id.label("archive_division_id"))
        .join(OcrSubtask, OcrResult.subtask_id == OcrSubtask.id)
        .join(OcrTask, OcrSubtask.task_id == OcrTask.id)
        .outerjoin(Archive, OcrResult.archive_id == Archive.id)
        .where(OcrResult.id == result_id)
    )
    query = _apply_division_scope(
        query,
        division_ids=user_info.get("division_ids"),
        division_expr=func.coalesce(Archive.division_id, OcrTask.division_id),
        requested_division_id=division_id,
    )
    result = await session.execute(query)
    row = result.first()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="审阅业务不存在")

    ocr_result: OcrResult = row[0]
    subtask: OcrSubtask = row[1]
    task: OcrTask = row[2]
    field_stats_subq = _base_review_query()
    stats_query = (
        select(
            func.coalesce(field_stats_subq.c.total_fields, 0).label("total_fields"),
            func.coalesce(field_stats_subq.c.confirmed_fields, 0).label("confirmed_fields"),
            func.coalesce(field_stats_subq.c.rejected_fields, 0).label("rejected_fields"),
            func.coalesce(field_stats_subq.c.uncertain_fields, 0).label("uncertain_fields"),
            func.coalesce(field_stats_subq.c.pending_fields, 0).label("pending_fields"),
        )
        .select_from(OcrResult)
        .outerjoin(field_stats_subq, field_stats_subq.c.ocr_result_id == OcrResult.id)
        .where(OcrResult.id == result_id)
    )
    stats_result = await session.execute(stats_query)
    stats_row = stats_result.first()
    field_stats = {
        "total_fields": int(stats_row.total_fields or 0) if stats_row else 0,
        "confirmed_fields": int(stats_row.confirmed_fields or 0) if stats_row else 0,
        "rejected_fields": int(stats_row.rejected_fields or 0) if stats_row else 0,
        "uncertain_fields": int(stats_row.uncertain_fields or 0) if stats_row else 0,
        "pending_fields": int(stats_row.pending_fields or 0) if stats_row else 0,
    }

    archive_payload = {}
    if ocr_result.archive_id is not None:
        archive_payload = (await archive_client.get_archives_with_files_batch([ocr_result.archive_id])).get(ocr_result.archive_id, {})

    archive_info = archive_payload.get("archive")
    files = archive_payload.get("files", [])
    fields = await crud.get_ocr_result_fields(session, ocr_result.id)
    batch_name_map = await _get_batch_name_map()

    return _build_workbench_item(
        result=ocr_result,
        task=task,
        subtask=subtask,
        batch_name=batch_name_map.get(task.batch_id or -1, f"批次 {task.batch_id or '-'}"),
        archive_info=archive_info,
        files=files,
        field_stats=field_stats,
        fields=fields,
    )


@router.put("/businesses/{result_id}/fields", response_model=MessageResponse)
async def update_review_workbench_fields(
    session: DBSession,
    user_info: CurrentUserInfo,
    result_id: int,
    request: ReviewWorkbenchBatchUpdateRequest,
) -> MessageResponse:
    """批量更新字段审阅结果"""
    result = await session.execute(
        select(
            OcrResult,
            OcrSubtask,
            OcrTask,
            Archive.division_id.label("archive_division_id"),
        )
        .join(OcrSubtask, OcrResult.subtask_id == OcrSubtask.id)
        .join(OcrTask, OcrSubtask.task_id == OcrTask.id)
        .outerjoin(Archive, OcrResult.archive_id == Archive.id)
        .where(OcrResult.id == result_id)
    )
    row = result.first()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="OCR结果不存在")

    ocr_result: OcrResult = row[0]
    archive_division_id = row[3]
    division_ids = user_info.get("division_ids")
    if division_ids is not None:
        effective_division_id = (
            int(archive_division_id)
            if archive_division_id is not None
            else int(ocr_result.division_id)
        )
        if not division_ids or effective_division_id not in division_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权访问该区县数据",
            )

    fields = await crud.get_ocr_result_fields(session, ocr_result.id)
    field_map = {field.id: field for field in fields}

    updated_count = 0
    for field_update in request.fields:
        field = field_map.get(field_update.field_id)
        if not field:
            continue

        reviewed_by = user_info.get("user_id")
        reviewed_at = get_datetime_utc()
        review_result = field_update.review_result
        if not review_result:
            review_result = (
                "accurate"
                if field_update.review_status == "confirmed"
                else "inaccurate"
                if field_update.review_status == "rejected"
                else "uncertain"
            )

        field.review_status = field_update.review_status
        field.review_result = review_result
        field.issue_category = field_update.issue_category
        field.issue_subcategory = field_update.issue_subcategory
        field.review_note = field_update.review_note
        field.check_status = (
            1
            if field_update.review_status == "confirmed"
            else 2
            if field_update.review_status == "rejected"
            else 0
        )
        field.check_remark = field_update.review_note
        field.field_corrected_value = field_update.field_corrected_value
        field.reviewed_by = reviewed_by
        field.reviewed_at = reviewed_at

        field.audit_status = (
            "pending"
            if field_update.review_status == "pending"
            else "approved"
            if field_update.review_status == "confirmed"
            else "rejected"
        )
        field.audit_decision = review_result
        field.audit_comment = field_update.review_note
        field.audited_by = reviewed_by
        field.audited_at = reviewed_at

        session.add(field)
        updated_count += 1

    await session.commit()
    return MessageResponse(
        success=True,
        message=f"已保存 {updated_count} 个字段的审阅结果",
        data={"updated_count": updated_count},
    )
