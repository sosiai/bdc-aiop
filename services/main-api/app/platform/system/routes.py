"""
系统配置模块 - API 路由

提供业务字段、档案类型、OCR模型等主数据的查询接口
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.api.deps import SessionDep
from app.platform.system.models import ArchiveType, BusinessField, OcrModel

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
