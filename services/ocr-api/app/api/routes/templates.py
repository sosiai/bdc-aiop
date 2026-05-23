"""
模板管理 API 路由
"""
from typing import Any

from fastapi import APIRouter, HTTPException, status
from sqlmodel import select as model_select

from app import crud
from app.api.deps import DBSession, CurrentUserInfo
from app.core.archive_client import archive_client
from app.models import OcrReturnField, OcrTemplate, TemplateField
from app.schemas import (
    MessageResponse,
    OcrTemplateCreate,
    OcrTemplateDetailResponse,
    OcrTemplateResponse,
    OcrTemplateUpdate,
    PaginatedResponse,
    TemplateFieldCreate,
    TemplateVersionResponse,
)

router = APIRouter(prefix="/dg/ocr/templates", tags=["OCR Templates"])


def _ensure_division_access(
    requested_division_id: int | None,
    division_ids: list[int] | None,
) -> None:
    if requested_division_id is None or division_ids is None:
        return
    if requested_division_id not in division_ids:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问该区县数据")


def _template_to_response(template: OcrTemplate, batch_id: int | None = None, batch_name: str | None = None) -> OcrTemplateResponse:
    """转换模板模型到响应"""
    return OcrTemplateResponse(
        id=template.id,
        name=template.name,
        archive_type=template.archive_type,
        archive_id=template.archive_id,
        batch_id=batch_id,
        batch_name=batch_name,
        description=template.description,
        model_name=template.model_name,
        model_provider=template.model_provider,
        status=template.status,
        current_version=template.current_version,
        division_id=template.division_id,
        created_at=template.created_at,
        updated_at=template.updated_at,
    )


@router.post("", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def create_template(
    session: DBSession,
    template_data: OcrTemplateCreate,
) -> MessageResponse:
    """
    创建 OCR 模板

    - **name**: 模板名称
    - **archive_type**: 档案类型 (买卖合同/产权证/登记申请书等)
    - **model_name**: 模型名称 (默认 qwen2-vl)
    - **system_prompt**: 系统提示词
    - **user_prompt**: 用户提示词
    - **output_schema**: 输出 JSON Schema
    - **version**: 初始版本配置
    """
    template_dict = template_data.model_dump()
    try:
        template = await crud.create_template(session, template_dict)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    return MessageResponse(
        success=True,
        message="模板创建成功",
        data={"template_id": str(template.id), "version": "1.0.0"},
    )


@router.get("", response_model=PaginatedResponse)
async def list_templates(
    session: DBSession,
    user_info: CurrentUserInfo,
    page: int = 1,
    page_size: int = 20,
    archive_type: str | None = None,
    status: str | None = None,
    division_id: int | None = None,
) -> PaginatedResponse:
    """
    获取 OCR 模板列表

    - **page**: 页码 (默认 1)
    - **page_size**: 每页数量 (默认 20)
    - **archive_type**: 按档案类型筛选
    - **status**: 按状态筛选 (draft/official/deprecated)
    - **x_division_ids**: 用户可访问的区县ID列表（通过请求头传递）
    """
    skip = (page - 1) * page_size
    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)

    templates, total = await crud.get_templates(
        session,
        skip=skip,
        limit=page_size,
        archive_type=archive_type,
        status=status,
        division_ids=[division_id] if division_id is not None else division_ids,
    )

    # 获取模板关联的档案批次信息
    archive_ids = [t.archive_id for t in templates if t.archive_id is not None]
    archive_batch_map: dict[int, dict] = {}
    if archive_ids:
        archive_batch_map = await archive_client.get_archives_with_files_batch(
            [int(aid) for aid in archive_ids if aid is not None]
        )

    # 构建模板响应列表
    template_responses = []
    for t in templates:
        batch_id = None
        batch_name = None
        if t.archive_id:
            archive_info = archive_batch_map.get(t.archive_id, {})
            archive_data = archive_info.get("archive", {})
            batch_id = archive_data.get("batch_id")
            # 获取批次名称
            if batch_id:
                batches = await archive_client.get_archive_batches()
                for batch in batches:
                    if int(batch.get("id")) == batch_id:
                        batch_name = batch.get("name")
                        break
        template_responses.append(_template_to_response(t, batch_id=batch_id, batch_name=batch_name))

    return PaginatedResponse(
        success=True,
        data=[tr.model_dump() for tr in template_responses],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if total > 0 else 0,
    )


@router.get("/{template_id}", response_model=OcrTemplateDetailResponse)
async def get_template(
    session: DBSession,
    user_info: CurrentUserInfo,
    template_id: int,
    division_id: int | None = None,
) -> OcrTemplateDetailResponse:
    """
    获取模板详情

    - **template_id**: 模板ID
    """
    template = await crud.get_template(session, template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )
    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)
    effective_divisions = [division_id] if division_id is not None else division_ids
    if effective_divisions is not None and len(effective_divisions) > 0:
        # division_id 为 NULL 的模板视为全局模板，可被所有区县访问
        if template.division_id is not None and template.division_id not in effective_divisions:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="模板不存在",
            )

    # 获取版本信息
    versions = await crud.get_template_versions(session, template_id)
    version_responses = [
        TemplateVersionResponse(
            id=v.id,
            version=v.version,
            change_type=v.change_type,
            change_description=v.change_description,
            is_active=v.is_active,
            system_prompt=v.system_prompt,
            user_prompt=v.user_prompt,
            output_schema=v.output_schema,
            created_at=v.created_at,
            division_id=v.division_id,
        )
        for v in versions
    ]

    # 构建详情响应（直接用 dict 避免 OcrTemplate 缺少 batch_id/batch_name 字段）
    return OcrTemplateDetailResponse(
        id=template.id,
        name=template.name,
        archive_type=template.archive_type,
        archive_id=template.archive_id,
        batch_id=None,
        batch_name=None,
        description=template.description,
        model_name=template.model_name,
        model_provider=template.model_provider,
        status=template.status,
        current_version=template.current_version,
        division_id=template.division_id,
        created_at=template.created_at,
        updated_at=template.updated_at,
        system_prompt=template.system_prompt,
        user_prompt=template.user_prompt,
        output_schema=template.output_schema,
        versions=version_responses,
    )


@router.put("/{template_id}", response_model=MessageResponse)
async def update_template(
    session: DBSession,
    template_id: int,
    template_data: OcrTemplateUpdate,
) -> MessageResponse:
    """
    更新 OCR 模板

    - **template_id**: 模板ID
    - **change_description**: 变更说明 (必填，将创建新版本)
    """
    if not template_data.change_description and not template_data.name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="变更说明不能为空",
        )

    template_dict = template_data.model_dump(exclude_unset=True)
    try:
        template = await crud.update_template(session, template_id, template_dict)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )

    return MessageResponse(
        success=True,
        message="模板更新成功",
        data={"template_id": str(template.id)},
    )


@router.delete("/{template_id}", response_model=MessageResponse)
async def delete_template(
    session: DBSession,
    template_id: int,
) -> MessageResponse:
    """
    删除 OCR 模板 (软删除)

    - **template_id**: 模板ID
    """
    success = await crud.delete_template(session, template_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )

    return MessageResponse(
        success=True,
        message="模板删除成功",
    )


@router.post("/{template_id}/publish", response_model=MessageResponse)
async def publish_template(
    session: DBSession,
    template_id: int,
) -> MessageResponse:
    """
    发布模板 (将草稿转为正式)

    - **template_id**: 模板ID
    """
    template = await crud.publish_template(session, template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )

    return MessageResponse(
        success=True,
        message="模板发布成功",
    )


@router.get("/{template_id}/fields", response_model=MessageResponse)
async def get_template_fields(
    session: DBSession,
    template_id: int,
) -> MessageResponse:
    """
    获取模板的字段映射配置

    - **template_id**: 模板ID
    """
    template = await crud.get_template(session, template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )

    # 获取最新版本
    version = await crud.get_latest_template_version(session, template_id)
    if not version:
        return MessageResponse(
            success=True,
            message="没有可用版本",
            data={"fields": []},
        )

    # 获取字段配置
    fields = await crud.get_template_version_fields(session, version.id)

    # 转换字段配置为响应格式
    field_configs = []
    for field in fields:
        # 获取返回字段
        result = await session.execute(
            model_select(OcrReturnField).where(OcrReturnField.template_field_id == field.id)
        )
        return_fields = list(result.scalars().all())

        field_configs.append({
            "id": field.id,
            "business_field_id": field.business_field_id,
            "business_field_name": field.business_field_name,
            "field_type": field.field_type,
            "field_priority": field.field_priority,
            "archive_type_priority": field.archive_type_priority,
            "description": field.description,
            "enum_values": field.enum_values,
            "return_fields": [
                {
                    "id": rf.id,
                    "label": rf.label,
                    "json_key": rf.json_key,
                    "priority": rf.priority,
                }
                for rf in return_fields
            ],
        })

    return MessageResponse(
        success=True,
        message="获取成功",
        data={"fields": field_configs, "version_id": version.id},
    )


@router.post("/{template_id}/rollback/{version_id}", response_model=MessageResponse)
async def rollback_template_version(
    session: DBSession,
    template_id: int,
    version_id: int,
) -> MessageResponse:
    """
    回滚模板到指定版本

    - **template_id**: 模板ID
    - **version_id**: 要回滚到的版本ID
    """
    template = await crud.rollback_template_version(session, template_id, version_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板或版本不存在",
        )

    return MessageResponse(
        success=True,
        message="模板已回滚到指定版本",
    )


@router.put("/{template_id}/fields", response_model=MessageResponse)
async def update_template_fields(
    session: DBSession,
    template_id: int,
    fields_data: list[TemplateFieldCreate],
    change_description: str = "更新字段配置",
) -> MessageResponse:
    """
    更新模板的字段映射配置

    - **template_id**: 模板ID
    - **fields_data**: 字段配置列表
    - **change_description**: 变更说明
    """
    from app.models import OcrReturnField, TemplateVersion, VersionChangeType

    template = await crud.get_template(session, template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )

    # 获取或创建新版本
    latest_version = await crud.get_latest_template_version(session, template_id)

    # 创建新版本
    import time
    if latest_version:
        parts = latest_version.version.split(".")
        major, minor, patch = int(parts[0]), int(parts[1]), int(parts[2])
        patch += 1
        new_version_str = f"{major}.{minor}.{patch}"
    else:
        new_version_str = "1.0.0"

    new_version = TemplateVersion(
        template_id=template_id,
        version=new_version_str,
        change_type=VersionChangeType.MINOR,
        change_description=change_description,
        is_active=False,
        system_prompt=template.system_prompt,
        user_prompt=template.user_prompt,
        output_schema=template.output_schema,
        division_id=template.division_id if template.division_id is not None else 0,
    )
    session.add(new_version)
    await session.flush()

    # 删除旧版本的字段配置（如果存在）
    if latest_version:
        old_fields = await crud.get_template_version_fields(session, latest_version.id)
        for old_field in old_fields:
            await session.delete(old_field)

    # 创建新字段配置
    for field_data in fields_data:
        field = TemplateField(
            version_id=new_version.id,
            business_field_id=field_data.business_field_id,
            business_field_name=field_data.business_field_name,
            field_type=field_data.field_type,
            field_priority=field_data.field_priority,
            archive_type_priority=field_data.archive_type_priority,
            description=field_data.description,
            enum_values=field_data.enum_values,
            division_id=template.division_id if template.division_id is not None else 0,
        )
        session.add(field)
        await session.flush()

        # 创建返回字段
        for rf_data in field_data.return_fields:
            rf = OcrReturnField(
                template_field_id=field.id,
                label=rf_data.label,
                json_key=rf_data.json_key,
                priority=rf_data.priority,
                division_id=template.division_id if template.division_id is not None else 0,
            )
            session.add(rf)

    await session.commit()

    return MessageResponse(
        success=True,
        message="字段配置已更新",
        data={"version_id": new_version.id, "version": new_version_str},
    )


@router.get("/{template_id}/history", response_model=MessageResponse)
async def get_template_history(
    session: DBSession,
    template_id: int,
    page: int = 1,
    page_size: int = 50,
) -> MessageResponse:
    """
    获取模板的变更历史记录

    - **template_id**: 模板ID
    - **page**: 页码 (默认 1)
    - **page_size**: 每页数量 (默认 50)
    """
    from app.schemas import OcrTemplateHistoryResponse

    # 检查模板是否存在
    template = await crud.get_template(session, template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )

    skip = (page - 1) * page_size
    histories, total = await crud.get_template_history(
        session,
        template_id=template_id,
        skip=skip,
        limit=page_size,
    )

    return MessageResponse(
        success=True,
        message="获取成功",
        data={
            "history": [
                OcrTemplateHistoryResponse(
                    id=h.id,
                    template_id=h.template_id,
                    action=h.action.value if hasattr(h.action, 'value') else h.action,
                    operator_id=h.operator_id,
                    detail=h.detail,
                    version=h.version,
                    created_at=h.created_at,
                ).model_dump()
                for h in histories
            ],
            "total": total,
            "page": page,
            "page_size": page_size,
        },
    )
