"""
OCR 任务管理 API 路由
"""
from datetime import datetime

from fastapi import APIRouter, HTTPException, status
from sqlmodel import select

from app import crud
from app.api.deps import DBSession, CurrentUserInfo
from app.core.archive_client import archive_client
from app.core.config import settings, get_ocr_processing_config
from app.core.mq import mq_producer
from app.core.interface_config_client import get_ocr_flow_config
from app.models import (
    OcrResult,
    OcrTask,
    OcrTemplate,
    SubtaskStatus,
    TaskStatus,
    TaskType,
)
from app.schemas import (
    OcrBatchPipelineCreate,
    OcrLookupBatchRetryRequest,
    MessageResponse,
    OcrPipelineCreate,
    OcrSubtaskResultResponse,
    OcrTaskCreate,
    OcrTaskDetailResponse,
    OcrTaskResponse,
    OcrSubtaskResponse,
    PaginatedResponse,
    SubtaskResultRequest,
    SubtaskResultResponse,
)

router = APIRouter(prefix="/dg/ocr/tasks", tags=["OCR Tasks"])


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


def _task_to_response(task: OcrTask) -> OcrTaskResponse:
    """转换任务模型到响应"""
    return OcrTaskResponse(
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
        concurrency=task.concurrency,
        created_at=task.created_at,
        started_at=task.started_at,
        completed_at=task.completed_at,
    )


@router.post("", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    session: DBSession,
    task_data: OcrTaskCreate,
) -> MessageResponse:
    """
    创建 OCR 批量任务

    - **task_type**: 任务类型 (validation/batch)
    - **priority**: 优先级 (HIGH/NORMAL/LOW)
    - **template_id**: 模板ID
    - **batch_id**: 批次ID (可选)
    - **archive_ids**: 指定档案ID列表 (可选，为空则处理整个批次)
    - **description**: 任务描述
    """
    # 验证模板存在
    template = await crud.get_template(session, task_data.template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )

    # 获取最新版本（优先使用激活版本，否则使用最新版本）
    current_version = await crud.get_active_template_version(session, task_data.template_id)
    if not current_version:
        current_version = await crud.get_latest_template_version(session, task_data.template_id)
    if not current_version:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="模板没有可用版本",
        )

    # 获取档案列表
    archive_ids = task_data.archive_ids or []

    # 如果没有指定 archive_ids，但指定了 batch_id，从 archive-api 获取
    if not archive_ids and task_data.batch_id:
        archives = await archive_client.get_archives_by_batch(
            batch_id=task_data.batch_id,
            division_id=template.division_id,
        )
        archive_ids = [a["id"] for a in archives if a.get("has_file")]

    if not archive_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="没有可处理的档案，请指定 archive_ids 或有效的 batch_id",
        )

    # 验证档案存在并获取文件路径（使用批量并行获取优化 N+1）
    archive_data = await archive_client.get_archives_with_files_batch(archive_ids)
    archive_files: dict[int, list[str]] = {}  # archive_id -> [file_path, ...]
    archive_infos: dict[int, dict] = {}  # archive_id -> archive info

    for archive_id in archive_ids:
        data = archive_data.get(archive_id, {"archive": None, "files": []})
        archive = data.get("archive")
        if not archive:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"档案 {archive_id} 不存在",
            )
        if not archive.get("has_file"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"档案 {archive_id} 没有关联文件",
            )

        # 获取文件路径
        files = data.get("files", [])
        file_paths = [f["file_path"] for f in files if f.get("file_path")]
        if not file_paths:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"档案 {archive_id} 没有可用的文件路径",
            )
        archive_files[archive_id] = file_paths
        archive_infos[archive_id] = archive

    # 创建任务
    task_dict = {
        "task_type": task_data.task_type,
        "priority": task_data.priority,
        "template_id": task_data.template_id,
        "batch_id": task_data.batch_id,
        "description": task_data.description,
        "division_id": task_data.division_id,
        "status": TaskStatus.PENDING,
        "total_count": len(archive_ids),
        "concurrency": task_data.concurrency,
    }
    task = await crud.create_ocr_task(session, task_dict)

    # 确定队列
    queue_name = {
        "HIGH": settings.OCR_QUEUE_HIGH,
        "NORMAL": settings.OCR_QUEUE_NORMAL,
        "LOW": settings.OCR_QUEUE_LOW,
    }.get(task_data.priority, settings.OCR_QUEUE_NORMAL)

    # 为每个档案创建子任务并发送 MQ 消息
    for archive_id in archive_ids:
        # 获取档案信息（使用预获取的数据，避免 N+1 查询）
        archive = archive_infos.get(archive_id)
        division_id = archive.get("division_id", 0) if archive else 0
        archive_dyid = (archive.get("dyid") or "") if archive else ""
        archive_business_id = archive.get("business_id") or f"BIZ-{archive_id}"
        img_type = template.archive_type

        # 按 img_type 路由队列（若有专用队列则优先使用）
        actual_queue = settings.OCR_IMG_TYPE_QUEUE_MAP.get(img_type, queue_name)

        subtask_dict = {
            "task_id": task.id,
            "archive_id": archive_id,
            "template_version_id": current_version.id,
            "status": SubtaskStatus.PENDING,
            "queue_name": actual_queue,
            "subtask_no": f"SUB-{task.id}-{archive_id}",
            "business_id": archive_business_id,
            "archive_type": img_type,
            "division_id": division_id,
            "dyid": archive_dyid,
            "ocr_image_type": img_type,
            "img_batch": 1,
        }
        subtask = await crud.create_ocr_subtask(session, subtask_dict)

        # 获取该档案的文件路径（使用预获取的数据）
        file_paths = archive_files.get(archive_id, [])

        # 获取 OCR Flow 配置（仅当 model_provider=internal 时使用）
        ocr_flow_config = None
        if template.model_provider.value == "internal":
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
            "archive_id": str(archive_id),
            "archive_type": img_type,
            "imgno": getattr(subtask, "imgno", None) or archive_id,
            "img_type": img_type,
            "file_paths": file_paths,
            "model_provider": template.model_provider.value,
            "concurrency": task_data.concurrency,
            "ollama_config": {
                "model_name": template.model_name,
                "system_prompt": current_version.system_prompt or "",
                "user_prompt": current_version.user_prompt or "",
                "timeout": 120,
            },
            "ocr_flow_config": ocr_flow_config,
            "output_schema": current_version.output_schema,
            "ocr_processing_config": get_ocr_processing_config(img_type),
        }

        # 测绘院大模型配置（model_provider=ceyuan 时使用，需要 workflow_id）
        if template.model_provider.value == "ceyuan":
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

        # 发送 MQ 消息
        message_id = await mq_producer.publish_task(
            queue_name=actual_queue,
            payload=payload,
            priority=task_data.priority,
        )

        # 更新子任务 message_id
        subtask.message_id = message_id

    # 更新任务开始时间
    task.started_at = datetime.utcnow()

    return MessageResponse(
        success=True,
        message="任务创建成功",
        data={
            "task_id": str(task.id),
            "total_count": len(archive_ids),
            "queue": queue_name,
        },
    )


@router.post("/pipeline", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def create_pipeline_task(
    session: DBSession,
    request: OcrPipelineCreate,
    user_info: CurrentUserInfo,
) -> MessageResponse:
    """单档案 OCR 全链路编排：预处理 -> 模板匹配 -> 任务创建 -> MQ 推送"""
    division_ids = user_info.get("division_ids")
    _ensure_division_access(request.division_id, division_ids)

    archive = await archive_client.get_archive(request.archive_id)
    if not archive:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="档案不存在")

    archive_division_id = archive.get("division_id")
    if request.division_id is not None and archive_division_id != request.division_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问该区县数据")

    task_division_id = (
        request.division_id
        if request.division_id is not None
        else archive_division_id
        if archive_division_id is not None
        else 0
    )

    if request.preprocess_first:
        preprocess_resp = await archive_client.preprocess_archive(
            request.archive_id,
            force=request.preprocess_force,
            preprocess_type=request.preprocess_type,
        )
        if not preprocess_resp.get("success", False):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"预处理失败: {preprocess_resp.get('message', 'unknown error')}",
            )

    template = None
    if request.template_id is not None:
        template = await crud.get_template(session, request.template_id)
    else:
        template = await crud.find_template_for_archive_type(
            session=session,
            archive_type=archive.get("archive_type", ""),
            division_id=task_division_id,
        )
    if not template:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="未匹配到可用模板")

    current_version = await crud.get_active_template_version(session, template.id)
    if not current_version:
        current_version = await crud.get_latest_template_version(session, template.id)
    if not current_version:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="模板没有可用版本")

    if not request.allow_reentry:
        existing_task = await crud.find_active_task_for_archive_template(
            session=session,
            archive_id=request.archive_id,
            template_id=template.id,
        )
        if existing_task:
            return MessageResponse(
                success=True,
                message="已存在进行中的任务，跳过重复创建",
                data={"task_id": str(existing_task.id), "deduplicated": True},
            )

    files = await archive_client.get_archive_files(request.archive_id)
    file_paths = [f["file_path"] for f in files if f.get("file_path")]
    if not file_paths:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="档案没有可用文件路径")

    task = await crud.create_ocr_task(
        session=session,
        task_data={
            "task_type": TaskType.BATCH,
            "priority": request.priority,
            "template_id": template.id,
            "description": request.description or f"全链路编排 archive_id={request.archive_id}",
            "division_id": task_division_id,
            "status": TaskStatus.PENDING,
            "total_count": 1,
            "concurrency": request.concurrency,
        },
    )
    queue_name = {
        "HIGH": settings.OCR_QUEUE_HIGH,
        "NORMAL": settings.OCR_QUEUE_NORMAL,
        "LOW": settings.OCR_QUEUE_LOW,
    }.get(request.priority, settings.OCR_QUEUE_NORMAL)

    img_type = template.archive_type
    archive_dyid = (archive.get("dyid") or "") if archive else ""
    archive_business_id = archive.get("business_id") or f"BIZ-{request.archive_id}"
    actual_queue = settings.OCR_IMG_TYPE_QUEUE_MAP.get(img_type, queue_name)

    subtask = await crud.create_ocr_subtask(
        session=session,
        subtask_data={
            "task_id": task.id,
            "archive_id": request.archive_id,
            "template_version_id": current_version.id,
            "status": SubtaskStatus.PENDING,
            "queue_name": actual_queue,
            "subtask_no": f"SUB-{task.id}-{request.archive_id}",
            "business_id": archive_business_id,
            "archive_type": img_type,
            "division_id": task_division_id,
            "dyid": archive_dyid,
            "ocr_image_type": img_type,
            "img_batch": 1,
        },
    )

    ocr_flow_config = None
    if template.model_provider.value == "internal":
        ocr_flow_config = await get_ocr_flow_config(session)
        if not ocr_flow_config:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="未找到 OCR Flow 接口配置")

    payload = {
        "task_id": str(task.id),
        "subtask_id": str(subtask.id),
        "division_id": task_division_id,
        "archive_id": str(request.archive_id),
        "archive_type": img_type,
        "imgno": getattr(subtask, "imgno", None) or request.archive_id,
        "img_type": img_type,
        "file_paths": file_paths,
        "model_provider": template.model_provider.value,
        "concurrency": request.concurrency,
        "ollama_config": {
            "model_name": template.model_name,
            "system_prompt": current_version.system_prompt or "",
            "user_prompt": current_version.user_prompt or "",
            "timeout": 120,
        },
        "ocr_flow_config": ocr_flow_config,
        "output_schema": current_version.output_schema,
        "ocr_processing_config": get_ocr_processing_config(img_type),
    }

    try:
        message_id = await mq_producer.publish_task(
            queue_name=actual_queue,
            payload=payload,
            priority=request.priority,
        )
    except Exception as exc:
        # 推送失败需要回写任务状态，避免“悬空 pending 任务”
        subtask.status = SubtaskStatus.FAILED
        subtask.error_message = f"MQ push failed: {exc}"
        task.status = TaskStatus.FAILED
        task.failed_count = 1
        task.progress = 100.0
        task.completed_at = datetime.utcnow()
        if hasattr(session, "flush"):
            await session.flush()
        if hasattr(session, "commit"):
            await session.commit()
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"OCR 任务推送失败: {exc}",
        ) from exc
    subtask.message_id = message_id
    task.started_at = datetime.utcnow()

    return MessageResponse(
        success=True,
        message="全链路任务创建成功",
        data={
            "task_id": str(task.id),
            "subtask_id": str(subtask.id),
            "template_id": template.id,
            "archive_id": request.archive_id,
            "queue": queue_name,
            "deduplicated": False,
        },
    )


@router.post("/pipeline/batch", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def create_batch_pipeline_tasks(
    session: DBSession,
    request: OcrBatchPipelineCreate,
    user_info: CurrentUserInfo,
) -> MessageResponse:
    """按批次触发 OCR 全链路编排任务"""
    division_ids = user_info.get("division_ids")
    _ensure_division_access(request.division_id, division_ids)

    archives = await archive_client.get_archives_by_batch(
        batch_id=request.batch_id,
        division_id=request.division_id,
    )
    archive_ids = [a["id"] for a in archives if a.get("has_file")]
    if not archive_ids:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="批次内无可处理档案")

    success_items: list[dict] = []
    failed_items: list[dict] = []

    for archive_id in archive_ids:
        try:
            resp = await create_pipeline_task(
                session=session,
                request=OcrPipelineCreate(
                    archive_id=archive_id,
                    template_id=request.template_id,
                    priority=request.priority,
                    division_id=request.division_id,
                    preprocess_first=request.preprocess_first,
                    preprocess_force=request.preprocess_force,
                    preprocess_type=request.preprocess_type,
                    allow_reentry=request.allow_reentry,
                    concurrency=request.concurrency,
                    description=request.description or f"批次编排 batch_id={request.batch_id}",
                ),
                user_info=user_info,
            )
            success_items.append(
                {
                    "archive_id": archive_id,
                    "task_id": resp.data.get("task_id") if resp.data else None,
                    "deduplicated": bool(resp.data.get("deduplicated")) if resp.data else False,
                }
            )
        except HTTPException as exc:
            failed_items.append(
                {
                    "archive_id": archive_id,
                    "status_code": exc.status_code,
                    "detail": exc.detail,
                }
            )

    return MessageResponse(
        success=len(success_items) > 0,
        message=f"批次编排完成: success={len(success_items)}, failed={len(failed_items)}",
        data={
            "batch_id": request.batch_id,
            "total": len(archive_ids),
            "success_count": len(success_items),
            "failed_count": len(failed_items),
            "success_items": success_items,
            "failed_items": failed_items,
        },
    )


@router.get("", response_model=PaginatedResponse)
async def list_tasks(
    session: DBSession,
    user_info: CurrentUserInfo,
    page: int = 1,
    page_size: int = 20,
    status: TaskStatus | None = None,
    task_type: str | None = None,
    division_id: int | None = None,
    batch_id: int | None = None,
) -> PaginatedResponse:
    """
    获取 OCR 任务列表

    - **page**: 页码
    - **page_size**: 每页数量
    - **status**: 按状态筛选
    - **task_type**: 按类型筛选
    - **x_division_ids**: 用户可访问的区县ID列表（通过请求头传递）
    """
    skip = (page - 1) * page_size
    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)

    tasks, total = await crud.get_ocr_tasks(
        session,
        skip=skip,
        limit=page_size,
        status=status,
        task_type=task_type,
        division_ids=[division_id] if division_id is not None else division_ids,
        batch_id=batch_id,
    )

    return PaginatedResponse(
        success=True,
        data=[_task_to_response(t).model_dump() for t in tasks],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if total > 0 else 0,
    )


@router.get("/{task_id}", response_model=OcrTaskDetailResponse)
async def get_task(
    session: DBSession,
    user_info: CurrentUserInfo,
    task_id: int,
    division_id: int | None = None,
) -> OcrTaskDetailResponse:
    """
    获取任务详情

    - **task_id**: 任务ID
    - **x_division_ids**: 用户可访问的区县ID列表（通过请求头传递）
    """
    task = await crud.get_ocr_task(session, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在",
        )

    # 数据访问隔离检查
    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)
    effective_divisions = [division_id] if division_id is not None else division_ids
    if effective_divisions is not None and len(effective_divisions) > 0:
        if task.division_id not in effective_divisions:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="任务不存在",
            )

    # 查询模板名称和档案类型
    template_name: str | None = None
    archive_type: str | None = None
    if task.template_id:
        tpl_result = await session.execute(
            select(OcrTemplate.name, OcrTemplate.archive_type).where(
                OcrTemplate.id == task.template_id
            )
        )
        tpl_row = tpl_result.one_or_none()
        if tpl_row:
            template_name = tpl_row[0]
            archive_type = tpl_row[1]

    # 查询批次名称和档案类型名称
    batch_name: str | None = None
    archive_type_name: str | None = None
    if task.batch_id:
        batch_info = await archive_client.get_archive_batch(task.batch_id)
        if batch_info:
            batch_name = batch_info.get("batch_name")
            archive_type_name = batch_info.get("archive_type_name")

    return OcrTaskDetailResponse(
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
        concurrency=task.concurrency,
        created_at=task.created_at,
        started_at=task.started_at,
        completed_at=task.completed_at,
        template_name=template_name,
        batch_name=batch_name,
        archive_type=archive_type,
        archive_type_name=archive_type_name,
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
            for s in task.subtasks
        ],
    )


@router.post("/{task_id}/pause", response_model=MessageResponse)
async def pause_task(
    session: DBSession,
    task_id: int,
) -> MessageResponse:
    """
    暂停任务

    - **task_id**: 任务ID
    注意：只能暂停 PENDING 状态的子任务，PROCESSING 状态的子任务正在被处理，无法暂停
    """
    task = await crud.get_ocr_task(session, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在",
        )

    if task.status not in (TaskStatus.PENDING, TaskStatus.PROCESSING):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="当前状态不允许暂停",
        )

    # 分离 PENDING 和 PROCESSING 状态的子任务
    pending_subtasks = [s for s in task.subtasks if s.status == SubtaskStatus.PENDING]
    processing_subtasks = [s for s in task.subtasks if s.status == SubtaskStatus.PROCESSING]

    # 按队列分组，同一个队列的消息一起移除
    queue_to_msg_ids: dict[str, list[str]] = {}
    for subtask in pending_subtasks:
        if subtask.message_id:
            q = subtask.queue_name or settings.OCR_QUEUE_NORMAL
            queue_to_msg_ids.setdefault(q, []).append(subtask.message_id)

    # 从各队列中移除消息
    for queue_name, msg_ids in queue_to_msg_ids.items():
        await mq_producer.find_and_remove_messages(queue_name, msg_ids)

    # 更新子任务状态为 PAUSED
    for subtask in pending_subtasks:
        subtask.status = SubtaskStatus.PAUSED

    # 注意：PROCESSING 状态的子任务无法暂停，只能等待 Worker 处理完成后自动停止
    # 更新任务状态
    if processing_subtasks:
        # 仍有处理中的子任务，任务状态保持 PROCESSING，直到所有子任务完成
        task.status = TaskStatus.PROCESSING
        message = f"任务已暂停，{len(pending_subtasks)} 个子任务已停止，{len(processing_subtasks)} 个正在处理中"
    else:
        task.status = TaskStatus.PAUSED
        message = "任务已暂停"

    return MessageResponse(
        success=True,
        message=message,
    )


@router.post("/{task_id}/resume", response_model=MessageResponse)
async def resume_task(
    session: DBSession,
    task_id: int,
) -> MessageResponse:
    """
    恢复任务

    - **task_id**: 任务ID
    """
    task = await crud.get_ocr_task(session, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在",
        )

    if task.status != TaskStatus.PAUSED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="当前状态不允许恢复",
        )

    # 重新发布所有 PAUSED 状态的子任务到 MQ
    paused_subtasks = [s for s in task.subtasks if s.status == SubtaskStatus.PAUSED]

    for subtask in paused_subtasks:
        # 获取模板信息（从 task.template_id），参考 create_task 重新构建 payload
        template = await crud.get_template(session, task.template_id)
        if not template:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"模板 {task.template_id} 不存在",
            )

        current_version = await crud.get_active_template_version(session, task.template_id)
        if not current_version:
            current_version = await crud.get_latest_template_version(session, task.template_id)
        if not current_version:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="模板没有可用版本",
            )

        archive = await archive_client.get_archive(subtask.archive_id)
        if not archive:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"档案 {subtask.archive_id} 不存在",
            )

        files = await archive_client.get_archive_files(subtask.archive_id)
        file_paths = [f["file_path"] for f in files if f.get("file_path")]
        if not file_paths:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"档案 {subtask.archive_id} 没有可用的文件路径",
            )

        ocr_flow_config = None
        if template.model_provider.value == "internal":
            ocr_flow_config = await get_ocr_flow_config(session)
            if not ocr_flow_config:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="未找到 OCR Flow 接口配置",
                )

        division_id = archive.get("division_id", 0) if archive else 0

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
                "system_prompt": current_version.system_prompt or "",
                "user_prompt": current_version.user_prompt or "",
                "timeout": 120,
            },
            "ocr_flow_config": ocr_flow_config,
            "output_schema": current_version.output_schema,
            "ocr_processing_config": get_ocr_processing_config(subtask.archive_type),
        }

        # 测绘院大模型配置（model_provider=ceyuan 时使用，需要 workflow_id）
        if template.model_provider.value == "ceyuan":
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

        queue_name = subtask.queue_name or settings.OCR_QUEUE_NORMAL
        priority = task.priority.value if hasattr(task.priority, "value") else task.priority

        new_message_id = await mq_producer.publish_task(
            queue_name=queue_name,
            payload=payload,
            priority=priority,
        )

        subtask.message_id = new_message_id
        subtask.status = SubtaskStatus.PENDING

    task.status = TaskStatus.PROCESSING

    return MessageResponse(
        success=True,
        message="任务已恢复",
    )


@router.post("/{task_id}/cancel", response_model=MessageResponse)
async def cancel_task(
    session: DBSession,
    task_id: int,
) -> MessageResponse:
    """
    取消任务

    - **task_id**: 任务ID
    """
    task = await crud.get_ocr_task(session, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在",
        )

    if task.status in (TaskStatus.COMPLETED, TaskStatus.CANCELLED):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="当前状态不允许取消",
        )

    # 收集所有非终态的子任务的 message_id
    active_subtasks = [
        s for s in task.subtasks
        if s.status not in (SubtaskStatus.COMPLETED, SubtaskStatus.FAILED, SubtaskStatus.CANCELLED)
    ]

    # 按队列分组，从队列移除消息
    queue_to_msg_ids: dict[str, list[str]] = {}
    for subtask in active_subtasks:
        if subtask.message_id:
            q = subtask.queue_name or settings.OCR_QUEUE_NORMAL
            queue_to_msg_ids.setdefault(q, []).append(subtask.message_id)

    for queue_name, msg_ids in queue_to_msg_ids.items():
        await mq_producer.find_and_remove_messages(queue_name, msg_ids)

    # 将所有子任务状态设为 CANCELLED
    for subtask in active_subtasks:
        subtask.status = SubtaskStatus.CANCELLED

    task.status = TaskStatus.CANCELLED

    return MessageResponse(
        success=True,
        message="任务已取消",
    )


@router.post("/subtasks/{subtask_id}/result", response_model=SubtaskResultResponse)
async def update_subtask_result(
    session: DBSession,
    subtask_id: int,
    result_data: SubtaskResultRequest,
) -> SubtaskResultResponse:
    """
    Worker 回调更新子任务结果

    - **subtask_id**: 子任务ID
    - **status**: 处理状态 SUCCESS/FAILED
    - **result_json**: OCR 结果 JSON
    - **error_message**: 错误信息
    - **processing_time_ms**: 处理耗时
    """
    subtask, task = await crud.update_subtask_from_worker_result(
        session=session,
        subtask_id=subtask_id,
        status=result_data.status,
        result_json=result_data.result_json,
        error_message=result_data.error_message,
        processing_time_ms=result_data.processing_time_ms,
        archive_client=archive_client,
    )

    if not subtask:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="子任务不存在",
        )

    return SubtaskResultResponse(
        success=True,
        message="结果已更新",
        task_status=task.status.value if task else None,
        task_progress=float(task.progress) if task else None,
    )


@router.post("/results/{ocr_result_id}/retry-parse", response_model=MessageResponse)
async def retry_parse_ocr_result(
    session: DBSession,
    ocr_result_id: int,
) -> MessageResponse:
    """
    重试解析 OCR 结果（补偿接口）

    - **ocr_result_id**: OCR 原始结果ID
    """
    ocr_result, fields_count, unions_count = await crud.retry_parse_ocr_result(
        session=session,
        ocr_result_id=ocr_result_id,
    )
    if not ocr_result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="OCR 结果不存在",
        )

    if ocr_result.parse_status == "failed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"解析失败: {ocr_result.parse_error or 'unknown error'}",
        )

    return MessageResponse(
        success=True,
        message="OCR 结果重解析成功",
        data={
            "ocr_result_id": str(ocr_result.id),
            "parse_status": ocr_result.parse_status,
            "fields_count": fields_count,
            "unions_count": unions_count,
        },
    )


@router.post("/results/{ocr_result_id}/retry-lookup", response_model=MessageResponse)
async def retry_lookup_ocr_result(
    session: DBSession,
    ocr_result_id: int,
) -> MessageResponse:
    """
    重试 OCR 标准值回查（补偿接口）

    - **ocr_result_id**: OCR 原始结果ID
    """
    ocr_result, stats = await crud.retry_lookup_ocr_result(
        session=session,
        ocr_result_id=ocr_result_id,
    )
    if not ocr_result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="OCR 结果不存在",
        )

    if ocr_result.lookup_status == "failed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"标准值回查失败: {ocr_result.lookup_error or 'unknown error'}",
        )

    return MessageResponse(
        success=True,
        message="OCR 标准值回查成功",
        data={
            "ocr_result_id": str(ocr_result.id),
            "lookup_status": ocr_result.lookup_status,
            "field_updated": stats["field_updated"],
            "union_updated": stats["union_updated"],
        },
    )


@router.post("/results/batch-retry-lookup", response_model=MessageResponse)
async def batch_retry_lookup_ocr_results(
    session: DBSession,
    request: OcrLookupBatchRetryRequest,
) -> MessageResponse:
    """批量重试 OCR 标准值回查"""
    summary = await crud.batch_retry_lookup_ocr_results(
        session=session,
        result_ids=request.result_ids,
        limit=request.limit,
        include_failed=request.include_failed,
    )
    return MessageResponse(
        success=True,
        message="批量 OCR 标准值回查完成",
        data=summary,
    )


@router.post("/subtasks/{subtask_id}/retry", response_model=MessageResponse)
async def retry_subtask(
    session: DBSession,
    subtask_id: int,
) -> MessageResponse:
    """
    重试失败的子任务

    - **subtask_id**: 子任务ID
    """
    subtask, task = await crud.retry_subtask(
        session=session,
        subtask_id=subtask_id,
        archive_client=archive_client,
    )

    if not subtask:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="子任务不存在或无法重试",
        )

    return MessageResponse(
        success=True,
        message="子任务已重新加入队列",
        data={
            "subtask_id": str(subtask.id),
            "retry_count": subtask.retry_count,
        },
    )


@router.get("/subtasks/{subtask_id}/result", response_model=OcrSubtaskResultResponse)
async def get_subtask_result(
    session: DBSession,
    user_info: CurrentUserInfo,
    subtask_id: int,
) -> OcrSubtaskResultResponse:
    """
    获取子任务的OCR解析结果

    - **subtask_id**: 子任务ID
    """
    # 查询子任务获取 division_id 进行数据隔离检查
    subtask = await crud.get_subtask(session, subtask_id)
    if not subtask:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="子任务不存在",
        )

    division_ids = user_info.get("division_ids")
    if division_ids is not None and len(division_ids) > 0:
        if subtask.division_id not in division_ids:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="子任务不存在",
            )

    result = await session.execute(
        select(OcrResult.ocr_result_json).where(
            OcrResult.subtask_id == subtask_id
        ).order_by(OcrResult.id.desc()).limit(1)
    )
    row = result.one_or_none()

    return OcrSubtaskResultResponse(
        subtask_id=subtask_id,
        ocr_result_json=row[0] if row else None,
    )


@router.post("/{task_id}/retry", response_model=MessageResponse)
async def retry_task(
    session: DBSession,
    task_id: int,
) -> MessageResponse:
    """
    重试任务中所有失败的子任务

    - **task_id**: 任务ID
    """
    task = await crud.get_ocr_task(session, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在",
        )

    if task.status not in (TaskStatus.COMPLETED, TaskStatus.FAILED):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只能重试已完成或失败的任务",
        )

    # 获取所有失败的子任务
    failed_subtasks = [s for s in task.subtasks if s.status == SubtaskStatus.FAILED]

    if not failed_subtasks:
        return MessageResponse(
            success=True,
            message="没有需要重试的子任务",
            data={"retry_count": 0},
        )

    # 重试每个失败的子任务
    retry_count = 0
    for subtask in failed_subtasks:
        success = await crud.retry_single_subtask(
            session=session,
            subtask_id=subtask.id,
            archive_client=archive_client,
        )
        if success:
            retry_count += 1

    # 更新任务状态
    task.status = TaskStatus.PROCESSING

    return MessageResponse(
        success=True,
        message=f"已重试 {retry_count} 个子任务",
        data={"retry_count": retry_count},
    )
