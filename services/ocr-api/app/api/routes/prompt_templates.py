"""
提示词模板管理 API 路由
"""
from fastapi import APIRouter, HTTPException, Query, status
from sqlmodel import select as model_select

from app import crud
from app.api.deps import DBSession, CurrentUserInfo
from app.models import PromptTemplate
from app.schemas import (
    MessageResponse,
    PaginatedResponse,
    PromptTemplateCreate,
    PromptTemplateListResponse,
    PromptTemplateResponse,
    PromptTemplateUpdate,
)

router = APIRouter(prefix="/dg/ocr/prompt-templates", tags=["OCR Prompt Templates"])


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


def _prompt_template_to_response(pt: PromptTemplate) -> PromptTemplateResponse:
    """转换提示词模板模型到响应"""
    return PromptTemplateResponse(
        id=pt.id,
        name=pt.name,
        description=pt.description,
        system_prompt=pt.system_prompt,
        user_prompt=pt.user_prompt,
        category=pt.category.value if hasattr(pt.category, 'value') else pt.category,
        is_default=pt.is_default,
        division_id=pt.division_id,
        created_by=pt.created_by,
        created_at=pt.created_at,
        updated_at=pt.updated_at,
    )


@router.post("", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def create_prompt_template(
    session: DBSession,
    prompt_template_data: PromptTemplateCreate,
    user_info: CurrentUserInfo,
    division_id: int | None = Query(None, description="区县ID"),
) -> MessageResponse:
    """
    创建提示词模板

    - **name**: 模板名称
    - **system_prompt**: 系统提示词
    - **user_prompt**: 用户提示词
    - **category**: 分类 (system/user)
    - **is_default**: 是否为默认模板
    """
    division_ids = user_info.get("division_ids")
    effective_division_id = division_id if division_id is not None else prompt_template_data.division_id
    _ensure_division_access(effective_division_id, division_ids)

    pt_dict = prompt_template_data.model_dump()
    pt_dict["created_by"] = user_info.get("user_id")
    if effective_division_id is not None:
        pt_dict["division_id"] = effective_division_id

    prompt_template = await crud.create_prompt_template(session, pt_dict)

    return MessageResponse(
        success=True,
        message="提示词模板创建成功",
        data={"prompt_template_id": str(prompt_template.id)},
    )


@router.get("", response_model=PromptTemplateListResponse)
async def list_prompt_templates(
    session: DBSession,
    user_info: CurrentUserInfo,
    category: str | None = None,
    search: str | None = None,
    page: int = 1,
    page_size: int = 20,
    division_id: int | None = Query(None, description="区县ID"),
) -> PromptTemplateListResponse:
    """
    获取提示词模板列表

    - **category**: 按分类筛选 (system/user)
    - **search**: 搜索名称或描述
    - **page**: 页码
    - **page_size**: 每页数量
    """
    skip = (page - 1) * page_size
    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)

    prompt_templates, total = await crud.get_prompt_templates(
        session,
        skip=skip,
        limit=page_size,
        category=category,
        search=search,
        division_ids=[division_id] if division_id is not None else division_ids,
    )

    return PromptTemplateListResponse(
        success=True,
        data=[_prompt_template_to_response(pt) for pt in prompt_templates],
        total=total,
    )


@router.get("/{prompt_template_id}", response_model=PromptTemplateResponse)
async def get_prompt_template(
    session: DBSession,
    prompt_template_id: int,
    user_info: CurrentUserInfo,
    division_id: int | None = Query(None, description="区县ID"),
) -> PromptTemplateResponse:
    """
    获取提示词模板详情

    - **prompt_template_id**: 提示词模板ID
    """
    prompt_template = await crud.get_prompt_template(session, prompt_template_id)
    if not prompt_template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="提示词模板不存在",
        )

    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)
    effective_division_ids = [division_id] if division_id is not None else division_ids
    if (
        effective_division_ids is not None
        and prompt_template.division_id is not None
        and prompt_template.division_id not in effective_division_ids
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问该区县数据",
        )

    return _prompt_template_to_response(prompt_template)


@router.put("/{prompt_template_id}", response_model=MessageResponse)
async def update_prompt_template(
    session: DBSession,
    prompt_template_id: int,
    prompt_template_data: PromptTemplateUpdate,
    user_info: CurrentUserInfo,
    division_id: int | None = Query(None, description="区县ID"),
) -> MessageResponse:
    """
    更新提示词模板

    - **prompt_template_id**: 提示词模板ID
    """
    prompt_template = await crud.get_prompt_template(session, prompt_template_id)
    if not prompt_template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="提示词模板不存在",
        )

    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)
    effective_division_ids = [division_id] if division_id is not None else division_ids
    if (
        effective_division_ids is not None
        and prompt_template.division_id is not None
        and prompt_template.division_id not in effective_division_ids
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问该区县数据",
        )

    pt_dict = prompt_template_data.model_dump(exclude_unset=True)
    prompt_template = await crud.update_prompt_template(session, prompt_template_id, pt_dict)

    return MessageResponse(
        success=True,
        message="提示词模板更新成功",
    )


@router.delete("/{prompt_template_id}", response_model=MessageResponse)
async def delete_prompt_template(
    session: DBSession,
    prompt_template_id: int,
    user_info: CurrentUserInfo,
    division_id: int | None = Query(None, description="区县ID"),
) -> MessageResponse:
    """
    删除提示词模板 (软删除)

    - **prompt_template_id**: 提示词模板ID
    """
    prompt_template = await crud.get_prompt_template(session, prompt_template_id)
    if not prompt_template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="提示词模板不存在",
        )

    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)
    effective_division_ids = [division_id] if division_id is not None else division_ids
    if (
        effective_division_ids is not None
        and prompt_template.division_id is not None
        and prompt_template.division_id not in effective_division_ids
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问该区县数据",
        )

    success = await crud.delete_prompt_template(session, prompt_template_id)

    return MessageResponse(
        success=True,
        message="提示词模板删除成功",
    )
