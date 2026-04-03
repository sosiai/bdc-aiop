"""
系统配置模块 - API 路由

提供业务字段、档案类型、OCR模型等主数据的查询接口
"""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.api.deps import SessionDep, CurrentUser, require_permission
from app.platform.system.models import (
    ArchiveType,
    ArchiveTypeCreate,
    ArchiveTypeUpdate,
    BusinessField,
    BusinessFieldCreate,
    BusinessFieldUpdate,
    OcrModel,
)

router = APIRouter(prefix="/dg", tags=["数据治理-主数据"])


# ===== 业务字段 =====

@router.get("/business-fields")
def list_business_fields(
    session: SessionDep,
    division_id: int | None = None,
    is_public: bool | None = None,
    is_active: bool = True,
    field_category: str | None = None,
) -> list[dict]:
    """
    获取业务字段列表

    - **division_id**: 区县ID（可选，返回该区县的私有字段）
    - **is_public**: 是否公开字段（可选）
    - **is_active**: 是否启用（默认True）
    - **field_category**: 字段分类（可选）
    """
    query = select(BusinessField).where(BusinessField.is_active == is_active)

    if division_id is not None:
        query = query.where(
            (BusinessField.division_id == division_id) | (BusinessField.is_public == True)
        )
    elif is_public is not None:
        query = query.where(BusinessField.is_public == is_public)

    if field_category:
        query = query.where(BusinessField.field_category == field_category)

    query = query.order_by(BusinessField.sort_order, BusinessField.id)
    fields = session.exec(query).all()

    return [
        {
            "id": f.id,
            "field_code": f.field_code,
            "field_name": f.field_name,
            "field_type": f.field_type,
            "field_category": f.field_category,
            "description": f.description,
            "validation_rule": f.validation_rule,
            "example_value": f.example_value,
            "is_enum": f.is_enum,
            "enum_values": f.enum_values,
            "enum_description": f.enum_description,
            "is_public": f.is_public,
            "division_id": f.division_id,
            "sort_order": f.sort_order,
        }
        for f in fields
    ]


@router.get("/business-fields/{field_id}")
def get_business_field(session: SessionDep, field_id: int) -> dict:
    """获取业务字段详情"""
    field = session.get(BusinessField, field_id)
    if not field:
        raise HTTPException(status_code=404, detail="业务字段不存在")
    return {
        "id": field.id,
        "field_code": field.field_code,
        "field_name": field.field_name,
        "field_type": field.field_type,
        "field_category": field.field_category,
        "description": field.description,
        "validation_rule": field.validation_rule,
        "example_value": field.example_value,
        "is_enum": field.is_enum,
        "enum_values": field.enum_values,
        "enum_description": field.enum_description,
        "is_public": field.is_public,
        "division_id": field.division_id,
        "sort_order": field.sort_order,
    }


@router.post(
    "/business-fields",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    dependencies=[require_permission("dg:field:create")],
)
def create_business_field(
    session: SessionDep,
    current_user: CurrentUser,
    field_data: BusinessFieldCreate,
) -> dict:
    """
    创建业务字段

    - **field_code**: 字段编码（唯一）
    - **field_name**: 字段名称
    - **field_type**: 字段类型（text/number/date/enum/boolean）
    - **is_enum**: 是否枚举类型
    - **enum_values**: 枚举值列表（JSON对象）
    """
    # 检查字段编码是否已存在
    existing = session.exec(
        select(BusinessField).where(BusinessField.field_code == field_data.field_code)
    ).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"字段编码 '{field_data.field_code}' 已存在",
        )

    field = BusinessField.model_validate(field_data)
    field.created_by = current_user.id
    session.add(field)
    session.commit()
    session.refresh(field)

    return {
        "id": field.id,
        "field_code": field.field_code,
        "field_name": field.field_name,
        "field_type": field.field_type,
        "field_category": field.field_category,
        "description": field.description,
        "validation_rule": field.validation_rule,
        "example_value": field.example_value,
        "is_enum": field.is_enum,
        "enum_values": field.enum_values,
        "enum_description": field.enum_description,
        "is_public": field.is_public,
        "division_id": field.division_id,
        "sort_order": field.sort_order,
    }


@router.put(
    "/business-fields/{field_id}",
    response_model=dict,
    dependencies=[require_permission("dg:field:update")],
)
def update_business_field(
    session: SessionDep,
    current_user: CurrentUser,
    field_id: int,
    field_data: BusinessFieldUpdate,
) -> dict:
    """
    更新业务字段

    所有字段可选，只更新提供的字段
    """
    field = session.get(BusinessField, field_id)
    if not field:
        raise HTTPException(status_code=404, detail="业务字段不存在")

    # 如果更新字段编码，检查唯一性
    if field_data.field_code is not None and field_data.field_code != field.field_code:
        existing = session.exec(
            select(BusinessField).where(
                BusinessField.field_code == field_data.field_code
            )
        ).first()
        if existing:
            raise HTTPException(
                status_code=400,
                detail=f"字段编码 '{field_data.field_code}' 已存在",
            )

    # 更新字段
    update_data = field_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(field, key, value)

    session.add(field)
    session.commit()
    session.refresh(field)

    return {
        "id": field.id,
        "field_code": field.field_code,
        "field_name": field.field_name,
        "field_type": field.field_type,
        "field_category": field.field_category,
        "description": field.description,
        "validation_rule": field.validation_rule,
        "example_value": field.example_value,
        "is_enum": field.is_enum,
        "enum_values": field.enum_values,
        "enum_description": field.enum_description,
        "is_public": field.is_public,
        "division_id": field.division_id,
        "sort_order": field.sort_order,
    }


@router.delete(
    "/business-fields/{field_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[require_permission("dg:field:delete")],
)
def delete_business_field(
    session: SessionDep,
    field_id: int,
) -> None:
    """
    删除业务字段

    支持软删除（设置 is_active=False）
    """
    field = session.get(BusinessField, field_id)
    if not field:
        raise HTTPException(status_code=404, detail="业务字段不存在")

    # 软删除：设置 is_active=False
    field.is_active = False
    session.add(field)
    session.commit()


# ===== 档案类型 =====

@router.get("/archive-types")
def list_archive_types(
    session: SessionDep,
    division_id: int | None = None,
    is_public: bool | None = None,
    is_active: bool = True,
    category: str | None = None,
) -> list[dict]:
    """
    获取档案类型列表

    - **division_id**: 区县ID（可选）
    - **is_public**: 是否公开（可选）
    - **is_active**: 是否启用（默认True）
    - **category**: 分类（可选）
    """
    query = select(ArchiveType).where(ArchiveType.is_active == is_active)

    if division_id is not None:
        query = query.where(
            (ArchiveType.division_id == division_id) | (ArchiveType.is_public == True)
        )
    elif is_public is not None:
        query = query.where(ArchiveType.is_public == is_public)

    if category:
        query = query.where(ArchiveType.category == category)

    query = query.order_by(ArchiveType.sort_order, ArchiveType.id)
    types = session.exec(query).all()

    return [
        {
            "id": t.id,
            "type_code": t.type_code,
            "type_name": t.type_name,
            "category": t.category,
            "parent_code": t.parent_code,
            "match_keywords": t.match_keywords,
            "match_logic": t.match_logic,
            "priority": t.priority,
            "is_public": t.is_public,
            "division_id": t.division_id,
            "sort_order": t.sort_order,
        }
        for t in types
    ]


@router.get("/archive-types/{type_id}")
def get_archive_type(session: SessionDep, type_id: int) -> dict:
    """获取档案类型详情"""
    archive_type = session.get(ArchiveType, type_id)
    if not archive_type:
        raise HTTPException(status_code=404, detail="档案类型不存在")
    return {
        "id": archive_type.id,
        "type_code": archive_type.type_code,
        "type_name": archive_type.type_name,
        "category": archive_type.category,
        "parent_code": archive_type.parent_code,
        "match_keywords": archive_type.match_keywords,
        "match_logic": archive_type.match_logic,
        "priority": archive_type.priority,
        "is_public": archive_type.is_public,
        "division_id": archive_type.division_id,
        "sort_order": archive_type.sort_order,
    }


@router.post(
    "/archive-types",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    dependencies=[require_permission("dg:field:create")],
)
def create_archive_type(
    session: SessionDep,
    current_user: CurrentUser,
    type_data: ArchiveTypeCreate,
) -> dict:
    """
    创建档案类型

    - **type_code**: 类型编码（唯一）
    - **type_name**: 类型名称
    - **match_keywords**: 匹配关键字（JSON对象）
    - **priority**: 优先级（数字越大优先级越高）
    """
    # 检查类型编码是否已存在
    existing = session.exec(
        select(ArchiveType).where(ArchiveType.type_code == type_data.type_code)
    ).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"类型编码 '{type_data.type_code}' 已存在",
        )

    archive_type = ArchiveType.model_validate(type_data)
    archive_type.created_by = current_user.id
    session.add(archive_type)
    session.commit()
    session.refresh(archive_type)

    return {
        "id": archive_type.id,
        "type_code": archive_type.type_code,
        "type_name": archive_type.type_name,
        "category": archive_type.category,
        "parent_code": archive_type.parent_code,
        "match_keywords": archive_type.match_keywords,
        "match_logic": archive_type.match_logic,
        "priority": archive_type.priority,
        "is_public": archive_type.is_public,
        "division_id": archive_type.division_id,
        "sort_order": archive_type.sort_order,
    }


@router.put(
    "/archive-types/{type_id}",
    response_model=dict,
    dependencies=[require_permission("dg:field:update")],
)
def update_archive_type(
    session: SessionDep,
    current_user: CurrentUser,
    type_id: int,
    type_data: ArchiveTypeUpdate,
) -> dict:
    """
    更新档案类型

    所有字段可选，只更新提供的字段
    """
    archive_type = session.get(ArchiveType, type_id)
    if not archive_type:
        raise HTTPException(status_code=404, detail="档案类型不存在")

    # 如果更新类型编码，检查唯一性
    if type_data.type_code is not None and type_data.type_code != archive_type.type_code:
        existing = session.exec(
            select(ArchiveType).where(
                ArchiveType.type_code == type_data.type_code
            )
        ).first()
        if existing:
            raise HTTPException(
                status_code=400,
                detail=f"类型编码 '{type_data.type_code}' 已存在",
            )

    # 更新字段
    update_data = type_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(archive_type, key, value)

    session.add(archive_type)
    session.commit()
    session.refresh(archive_type)

    return {
        "id": archive_type.id,
        "type_code": archive_type.type_code,
        "type_name": archive_type.type_name,
        "category": archive_type.category,
        "parent_code": archive_type.parent_code,
        "match_keywords": archive_type.match_keywords,
        "match_logic": archive_type.match_logic,
        "priority": archive_type.priority,
        "is_public": archive_type.is_public,
        "division_id": archive_type.division_id,
        "sort_order": archive_type.sort_order,
    }


@router.delete(
    "/archive-types/{type_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[require_permission("dg:field:delete")],
)
def delete_archive_type(
    session: SessionDep,
    type_id: int,
) -> None:
    """
    删除档案类型

    支持软删除（设置 is_active=False）
    """
    archive_type = session.get(ArchiveType, type_id)
    if not archive_type:
        raise HTTPException(status_code=404, detail="档案类型不存在")

    # 软删除：设置 is_active=False
    archive_type.is_active = False
    session.add(archive_type)
    session.commit()


# ===== OCR 模型 =====

@router.get("/ocr-models")
def list_ocr_models(
    session: SessionDep,
    provider: str | None = None,
    is_active: bool = True,
) -> list[dict]:
    """
    获取 OCR 模型列表

    - **provider**: 提供方（ollama/internal/custom）
    - **is_active**: 是否启用（默认True）
    """
    query = select(OcrModel).where(OcrModel.is_active == is_active)

    if provider:
        query = query.where(OcrModel.provider == provider)

    query = query.order_by(OcrModel.id)
    models = session.exec(query).all()

    return [
        {
            "id": m.id,
            "model_name": m.model_name,
            "provider": m.provider,
            "endpoint_url": m.endpoint_url,
            "timeout_seconds": m.timeout_seconds,
        }
        for m in models
    ]


@router.get("/ocr-models/{model_id}")
def get_ocr_model(session: SessionDep, model_id: int) -> dict:
    """获取 OCR 模型详情"""
    model = session.get(OcrModel, model_id)
    if not model:
        raise HTTPException(status_code=404, detail="OCR模型不存在")
    return {
        "id": model.id,
        "model_name": model.model_name,
        "provider": model.provider,
        "endpoint_url": model.endpoint_url,
        "timeout_seconds": model.timeout_seconds,
    }
