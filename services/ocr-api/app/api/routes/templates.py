"""
模板管理 API 路由
"""
from typing import Any

from fastapi import APIRouter, HTTPException, status
from sqlmodel import select

from app import crud
from app.api.deps import DBSession, CurrentUserInfo
from app.models import OcrTemplate
from app.schemas import (
    MessageResponse,
    OcrTemplateCreate,
    OcrTemplateDetailResponse,
    OcrTemplateResponse,
    OcrTemplateUpdate,
    PaginatedResponse,
    TemplateVersionResponse,
)

router = APIRouter(prefix="/dg/ocr/templates", tags=["OCR Templates"])


def _template_to_response(template: OcrTemplate) -> OcrTemplateResponse:
    """转换模板模型到响应"""
    return OcrTemplateResponse(
        id=template.id,
        name=template.name,
        archive_type=template.archive_type,
        archive_id=template.archive_id,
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
    template = await crud.create_template(session, template_dict)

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

    templates, total = await crud.get_templates(
        session,
        skip=skip,
        limit=page_size,
        archive_type=archive_type,
        status=status,
        division_ids=division_ids,
    )

    return PaginatedResponse(
        success=True,
        data=[_template_to_response(t).model_dump() for t in templates],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if total > 0 else 0,
    )


@router.get("/{template_id}", response_model=OcrTemplateDetailResponse)
async def get_template(
    session: DBSession,
    template_id: int,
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

    # 获取版本信息
    versions = await crud.get_template_versions(session, template_id)

    return OcrTemplateDetailResponse(
        id=template.id,
        name=template.name,
        archive_type=template.archive_type,
        archive_id=template.archive_id,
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
        versions=[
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
            )
            for v in versions
        ],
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
    template = await crud.update_template(session, template_id, template_dict)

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
