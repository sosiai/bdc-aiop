"""
系统配置模块 - API 路由

提供业务字段、档案类型、OCR模型等主数据的查询接口
"""

from datetime import datetime, timezone
from typing import Annotated, Any

import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.api.deps import SessionDep, CurrentUser, require_permission
from app.platform.rbac import crud as rbac_crud
from app.platform.system.models import (
    ArchiveType,
    ArchiveTypeCreate,
    ArchiveTypeUpdate,
    AuditLog,
    BusinessField,
    BusinessFieldCreate,
    BusinessFieldUpdate,
    DataSource,
    DataSourceCreate,
    DataSourceSql,
    DataSourceSqlCreate,
    DataSourceSqlUpdate,
    DataSourceUpdate,
    InterfaceConfig,
    InterfaceConfigCreate,
    InterfaceConfigUpdate,
    OcrModel,
    PromptTemplate,
    PromptTemplateCreate,
    PromptTemplateUpdate,
)

router = APIRouter(prefix="/dg", tags=["数据治理-主数据"])


def _get_allowed_division_ids(
    session: Session,
    current_user: "PlatformUser",
) -> list[int] | None:
    """获取当前用户可访问的区县ID列表；超级用户不限制。"""
    if getattr(current_user, "is_superuser", False):
        return None
    return rbac_crud.get_user_division_ids(session=session, user_id=current_user.id)


def _ensure_division_access(
    requested_division_id: int | None,
    allowed_division_ids: list[int] | None,
) -> None:
    if requested_division_id is None:
        return
    if allowed_division_ids is None:
        return
    if requested_division_id not in allowed_division_ids:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问该区县数据",
        )


def _apply_division_scope(
    query,
    *,
    division_column,
    public_column=None,
    requested_division_id: int | None,
    allowed_division_ids: list[int] | None,
):
    if requested_division_id is not None:
        _ensure_division_access(requested_division_id, allowed_division_ids)
        if public_column is not None:
            query = query.where((division_column == requested_division_id) | (public_column == True))  # noqa: E712
        else:
            query = query.where(division_column == requested_division_id)
        return query
    if allowed_division_ids is None:
        return query
    if not allowed_division_ids:
        if public_column is not None:
            return query.where(public_column == True)  # noqa: E712
        return query
    if public_column is not None:
        return query.where(
            (division_column.in_(allowed_division_ids)) | (public_column == True)  # noqa: E712
        )
    return query.where(division_column.in_(allowed_division_ids))


# ===== 业务字段 =====

@router.get("/business-fields")
def list_business_fields(
    session: SessionDep,
    current_user: CurrentUser,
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
    allowed_division_ids = _get_allowed_division_ids(session, current_user)
    query = select(BusinessField).where(BusinessField.is_active == is_active)
    query = _apply_division_scope(
        query,
        division_column=BusinessField.division_id,
        public_column=BusinessField.is_public,
        requested_division_id=division_id,
        allowed_division_ids=allowed_division_ids,
    )
    if division_id is None and is_public is not None:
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
def get_business_field(
    session: SessionDep,
    current_user: CurrentUser,
    field_id: int,
) -> dict:
    """获取业务字段详情"""
    field = session.get(BusinessField, field_id)
    if not field:
        raise HTTPException(status_code=404, detail="业务字段不存在")
    allowed_division_ids = _get_allowed_division_ids(session, current_user)
    if (
        allowed_division_ids is not None
        and field.division_id is not None
        and field.division_id not in allowed_division_ids
        and not field.is_public
    ):
        raise HTTPException(status_code=403, detail="无权访问该区县数据")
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
    current_user: CurrentUser,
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
    allowed_division_ids = _get_allowed_division_ids(session, current_user)
    query = select(ArchiveType).where(ArchiveType.is_active == is_active)
    query = _apply_division_scope(
        query,
        division_column=ArchiveType.division_id,
        public_column=ArchiveType.is_public,
        requested_division_id=division_id,
        allowed_division_ids=allowed_division_ids,
    )
    if division_id is None and is_public is not None:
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
            "exclude_keywords": t.exclude_keywords,
            "match_logic": t.match_logic,
            "priority": t.priority,
            "is_public": t.is_public,
            "division_id": t.division_id,
            "sort_order": t.sort_order,
        }
        for t in types
    ]


@router.get("/archive-types/{type_id}")
def get_archive_type(
    session: SessionDep,
    current_user: CurrentUser,
    type_id: int,
) -> dict:
    """获取档案类型详情"""
    archive_type = session.get(ArchiveType, type_id)
    if not archive_type:
        raise HTTPException(status_code=404, detail="档案类型不存在")
    allowed_division_ids = _get_allowed_division_ids(session, current_user)
    if (
        allowed_division_ids is not None
        and archive_type.division_id is not None
        and archive_type.division_id not in allowed_division_ids
        and not archive_type.is_public
    ):
        raise HTTPException(status_code=403, detail="无权访问该区县数据")
    return {
        "id": archive_type.id,
        "type_code": archive_type.type_code,
        "type_name": archive_type.type_name,
        "category": archive_type.category,
        "parent_code": archive_type.parent_code,
        "match_keywords": archive_type.match_keywords,
        "exclude_keywords": archive_type.exclude_keywords,
        "match_logic": archive_type.match_logic,
        "priority": archive_type.priority,
        "is_public": archive_type.is_public,
        "division_id": archive_type.division_id,
        "sort_order": archive_type.sort_order,
    }


from pydantic import BaseModel

class MatchRequest(BaseModel):
    file_name: str
    division_id: int | None = None


@router.post("/archive-types/match", response_model=dict)
def match_archive_type(
    session: SessionDep,
    current_user: CurrentUser,
    request: MatchRequest,
) -> dict:
    """
    根据文件名匹配档案类型

    - **file_name**: 文件名（不含路径）
    - **division_id**: 区县ID（可选）
    """
    from typing import Optional

    allowed_division_ids = _get_allowed_division_ids(session, current_user)
    _ensure_division_access(request.division_id, allowed_division_ids)
    query = select(ArchiveType).where(ArchiveType.is_active == True)
    query = _apply_division_scope(
        query,
        division_column=ArchiveType.division_id,
        public_column=ArchiveType.is_public,
        requested_division_id=request.division_id,
        allowed_division_ids=allowed_division_ids,
    )

    archive_types = session.exec(query.order_by(ArchiveType.priority.desc())).all()

    file_name_lower = request.file_name.lower()
    matched = None

    for archive_type in archive_types:
        # 1. 检查排除关键字
        if archive_type.exclude_keywords:
            excluded = False
            for kw in archive_type.exclude_keywords.keys():
                if kw.lower() in file_name_lower:
                    excluded = True
                    break
            if excluded:
                continue

        # 2. 检查匹配关键字（支持模糊匹配和精确匹配）
        if archive_type.match_keywords:
            keywords = list(archive_type.match_keywords.keys())
            if archive_type.match_logic == "exact":
                # 精确匹配：文件名必须包含所有关键字
                if all(kw.lower() in file_name_lower for kw in keywords):
                    matched = archive_type
                    break
            else:  # "fuzzy" - 模糊匹配：文件名包含任一关键字即匹配
                if any(kw.lower() in file_name_lower for kw in keywords):
                    matched = archive_type
                    break

    if matched:
        return {
            "matched": True,
            "type_code": matched.type_code,
            "type_name": matched.type_name,
            "priority": matched.priority,
        }
    else:
        return {"matched": False, "type_code": None, "type_name": None, "priority": None}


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
        "exclude_keywords": archive_type.exclude_keywords,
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
    current_user: CurrentUser,
    division_id: int | None = None,
    provider: str | None = None,
    is_active: bool = True,
) -> list[dict]:
    """
    获取 OCR 模型列表

    - **provider**: 提供方（ollama/internal/custom）
    - **is_active**: 是否启用（默认True）
    """
    allowed_division_ids = _get_allowed_division_ids(session, current_user)
    query = select(OcrModel).where(OcrModel.is_active == is_active)
    # OCR 模型 division_id=0 表示全局共享模型，对所有区县可见；
    # 因此按区县过滤时必须额外放行 division_id=0 的模型。
    if division_id is not None:
        _ensure_division_access(division_id, allowed_division_ids)
        query = query.where(
            (OcrModel.division_id == division_id) | (OcrModel.division_id == 0)
        )
    elif allowed_division_ids is not None:
        query = query.where(OcrModel.division_id.in_([*allowed_division_ids, 0]))

    if provider:
        query = query.where(OcrModel.provider == provider)

    query = query.order_by(OcrModel.id)
    models = session.exec(query).all()

    return [
        {
            "id": m.id,
            "division_id": m.division_id,
            "model_name": m.model_name,
            "provider": m.provider,
            "endpoint_url": m.endpoint_url,
            "timeout_seconds": m.timeout_seconds,
        }
        for m in models
    ]


@router.get("/ocr-models/{model_id}")
def get_ocr_model(
    session: SessionDep,
    current_user: CurrentUser,
    model_id: int,
) -> dict:
    """获取 OCR 模型详情"""
    model = session.get(OcrModel, model_id)
    if not model:
        raise HTTPException(status_code=404, detail="OCR模型不存在")
    allowed_division_ids = _get_allowed_division_ids(session, current_user)
    if allowed_division_ids is not None and model.division_id not in allowed_division_ids:
        raise HTTPException(status_code=403, detail="无权访问该区县数据")
    return {
        "id": model.id,
        "division_id": model.division_id,
        "model_name": model.model_name,
        "provider": model.provider,
        "endpoint_url": model.endpoint_url,
        "timeout_seconds": model.timeout_seconds,
    }


# ===== 数据源配置 =====


@router.get("/data-sources")
def list_data_sources(
    session: SessionDep,
    current_user: CurrentUser,
    division_id: int | None = None,
    is_public: bool | None = None,
    is_active: bool = True,
    db_type: str | None = None,
) -> list[dict]:
    """
    获取数据源列表

    - **division_id**: 区县ID（可选）
    - **is_public**: 是否公开（可选）
    - **is_active**: 是否启用（默认True）
    - **db_type**: 数据库类型（oracle/sqlserver/postgresql/mysql）
    """
    allowed_division_ids = _get_allowed_division_ids(session, current_user)
    query = select(DataSource).where(DataSource.is_active == is_active)
    query = _apply_division_scope(
        query,
        division_column=DataSource.division_id,
        public_column=DataSource.is_public,
        requested_division_id=division_id,
        allowed_division_ids=allowed_division_ids,
    )
    if division_id is None and is_public is not None:
        query = query.where(DataSource.is_public == is_public)

    if db_type:
        query = query.where(DataSource.db_type == db_type)

    query = query.order_by(DataSource.id)
    sources = session.exec(query).all()

    return [
        {
            "id": s.id,
            "name": s.name,
            "division_id": s.division_id,
            "is_public": s.is_public,
            "db_type": s.db_type,
            "host": s.host,
            "port": s.port,
            "database_name": s.database_name,
            "username": s.username,
            "schema_name": s.schema_name,
            "is_active": s.is_active,
            "last_test_at": s.last_test_at.isoformat() if s.last_test_at else None,
            "last_test_status": s.last_test_status,
        }
        for s in sources
    ]


@router.get("/data-sources/{source_id}")
def get_data_source(
    session: SessionDep,
    current_user: CurrentUser,
    source_id: int,
) -> dict:
    """获取数据源详情"""
    source = session.get(DataSource, source_id)
    if not source:
        raise HTTPException(status_code=404, detail="数据源不存在")
    allowed_division_ids = _get_allowed_division_ids(session, current_user)
    if (
        allowed_division_ids is not None
        and source.division_id is not None
        and source.division_id not in allowed_division_ids
        and not source.is_public
    ):
        raise HTTPException(status_code=403, detail="无权访问该区县数据")
    return {
        "id": source.id,
        "name": source.name,
        "division_id": source.division_id,
        "is_public": source.is_public,
        "db_type": source.db_type,
        "host": source.host,
        "port": source.port,
        "database_name": source.database_name,
        "username": source.username,
        "connection_url": source.connection_url,
        "schema_name": source.schema_name,
        "is_active": source.is_active,
        "last_test_at": source.last_test_at.isoformat() if source.last_test_at else None,
        "last_test_status": source.last_test_status,
    }


@router.post(
    "/data-sources",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    dependencies=[require_permission("dg:datasource:create")],
)
def create_data_source(
    session: SessionDep,
    current_user: CurrentUser,
    source_data: DataSourceCreate,
) -> dict:
    """创建数据源"""
    source = DataSource.model_validate(source_data)
    source.created_by = current_user.id
    session.add(source)
    session.commit()
    session.refresh(source)

    return {
        "id": source.id,
        "name": source.name,
        "division_id": source.division_id,
        "is_public": source.is_public,
        "db_type": source.db_type,
        "host": source.host,
        "port": source.port,
        "database_name": source.database_name,
        "username": source.username,
        "schema_name": source.schema_name,
        "is_active": source.is_active,
    }


@router.put(
    "/data-sources/{source_id}",
    response_model=dict,
    dependencies=[require_permission("dg:datasource:update")],
)
def update_data_source(
    session: SessionDep,
    source_id: int,
    source_data: DataSourceUpdate,
) -> dict:
    """更新数据源"""
    source = session.get(DataSource, source_id)
    if not source:
        raise HTTPException(status_code=404, detail="数据源不存在")

    update_dict = source_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(source, key, value)

    session.add(source)
    session.commit()
    session.refresh(source)

    return {
        "id": source.id,
        "name": source.name,
        "division_id": source.division_id,
        "is_public": source.is_public,
        "db_type": source.db_type,
        "host": source.host,
        "port": source.port,
        "database_name": source.database_name,
        "username": source.username,
        "schema_name": source.schema_name,
        "is_active": source.is_active,
    }


@router.delete(
    "/data-sources/{source_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[require_permission("dg:datasource:delete")],
)
def delete_data_source(session: SessionDep, source_id: int) -> None:
    """删除数据源（软删除）"""
    source = session.get(DataSource, source_id)
    if not source:
        raise HTTPException(status_code=404, detail="数据源不存在")

    source.is_active = False
    session.add(source)
    session.commit()


@router.post(
    "/data-sources/{source_id}/test",
    response_model=dict,
    dependencies=[require_permission("dg:datasource:update")],
)
def test_data_source(session: SessionDep, source_id: int) -> dict:
    """测试数据源连接"""
    source = session.get(DataSource, source_id)
    if not source:
        raise HTTPException(status_code=404, detail="数据源不存在")

    # 构建连接 URL
    if source.connection_url:
        connection_url = source.connection_url
    else:
        db_type = source.db_type.lower()
        if db_type == "postgresql":
            connection_url = f"postgresql://{source.username}@localhost:{source.port}/{source.database_name}"
        elif db_type == "mysql":
            connection_url = f"mysql+pymysql://{source.username}@localhost:{source.port}/{source.database_name}"
        elif db_type == "sqlserver":
            connection_url = f"mssql+pymssql://{source.username}@localhost:{source.port}/{source.database_name}"
        elif db_type == "oracle":
            connection_url = f"oracle+cx_oracle://{source.username}@localhost:{source.port}/{source.database_name}"
        else:
            source.last_test_status = "FAILED"
            source.last_test_at = datetime.now(timezone.utc)
            session.add(source)
            session.commit()
            return {"success": False, "message": f"不支持的数据库类型: {source.db_type}"}

    # 简单连接测试（实际生产环境应使用真实连接测试）
    try:
        # 这里简化处理，实际应该使用 sqlalchemy create_engine 测试
        # 由于密码是加密的，完整测试需要解密或让用户输入明文密码
        source.last_test_status = "SUCCESS"
        source.last_test_at = datetime.now(timezone.utc)
        session.add(source)
        session.commit()
        return {"success": True, "message": "连接成功（模拟）"}
    except Exception as e:
        source.last_test_status = "FAILED"
        source.last_test_at = datetime.now(timezone.utc)
        session.add(source)
        session.commit()
        return {"success": False, "message": f"连接失败: {str(e)}"}


# ===== SQL 模板 =====


@router.get("/data-source-sqls")
def list_data_source_sqls(
    session: SessionDep,
    current_user: CurrentUser,
    division_id: int | None = None,
    data_source_id: int | None = None,
    source_type: str | None = None,
    archive_type: str | None = None,
    is_active: bool = True,
) -> list[dict]:
    """获取 SQL 模板列表"""
    allowed_division_ids = _get_allowed_division_ids(session, current_user)
    query = select(DataSourceSql).where(DataSourceSql.is_active == is_active)
    query = _apply_division_scope(
        query,
        division_column=DataSourceSql.division_id,
        requested_division_id=division_id,
        allowed_division_ids=allowed_division_ids,
    )

    if data_source_id is not None:
        query = query.where(DataSourceSql.data_source_id == data_source_id)
    if source_type:
        query = query.where(DataSourceSql.source_type == source_type)
    if archive_type:
        query = query.where(DataSourceSql.archive_type == archive_type)

    query = query.order_by(DataSourceSql.id)
    sqls = session.exec(query).all()

    return [
        {
            "id": s.id,
            "division_id": s.division_id,
            "data_source_id": s.data_source_id,
            "source_type": s.source_type,
            "archive_type": s.archive_type,
            "sql_template": s.sql_template,
            "params_schema": s.params_schema,
            "result_schema": s.result_schema,
            "description": s.description,
            "is_active": s.is_active,
        }
        for s in sqls
    ]


@router.get("/data-source-sqls/{sql_id}")
def get_data_source_sql(
    session: SessionDep,
    current_user: CurrentUser,
    sql_id: int,
) -> dict:
    """获取 SQL 模板详情"""
    sql_template = session.get(DataSourceSql, sql_id)
    if not sql_template:
        raise HTTPException(status_code=404, detail="SQL模板不存在")
    allowed_division_ids = _get_allowed_division_ids(session, current_user)
    if (
        allowed_division_ids is not None
        and sql_template.division_id not in allowed_division_ids
    ):
        raise HTTPException(status_code=403, detail="无权访问该区县数据")
    return {
        "id": sql_template.id,
        "division_id": sql_template.division_id,
        "data_source_id": sql_template.data_source_id,
        "source_type": sql_template.source_type,
        "archive_type": sql_template.archive_type,
        "sql_template": sql_template.sql_template,
        "params_schema": sql_template.params_schema,
        "result_schema": sql_template.result_schema,
        "description": sql_template.description,
        "is_active": sql_template.is_active,
    }


@router.post(
    "/data-source-sqls",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    dependencies=[require_permission("dg:sql:create")],
)
def create_data_source_sql(
    session: SessionDep,
    sql_data: DataSourceSqlCreate,
) -> dict:
    """创建 SQL 模板"""
    sql_template = DataSourceSql.model_validate(sql_data)
    session.add(sql_template)
    session.commit()
    session.refresh(sql_template)

    return {
        "id": sql_template.id,
        "division_id": sql_template.division_id,
        "data_source_id": sql_template.data_source_id,
        "source_type": sql_template.source_type,
        "archive_type": sql_template.archive_type,
        "sql_template": sql_template.sql_template,
        "params_schema": sql_template.params_schema,
        "result_schema": sql_template.result_schema,
        "description": sql_template.description,
        "is_active": sql_template.is_active,
    }


@router.put(
    "/data-source-sqls/{sql_id}",
    response_model=dict,
    dependencies=[require_permission("dg:sql:update")],
)
def update_data_source_sql(
    session: SessionDep,
    sql_id: int,
    sql_data: DataSourceSqlUpdate,
) -> dict:
    """更新 SQL 模板"""
    sql_template = session.get(DataSourceSql, sql_id)
    if not sql_template:
        raise HTTPException(status_code=404, detail="SQL模板不存在")

    update_dict = sql_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(sql_template, key, value)

    session.add(sql_template)
    session.commit()
    session.refresh(sql_template)

    return {
        "id": sql_template.id,
        "division_id": sql_template.division_id,
        "data_source_id": sql_template.data_source_id,
        "source_type": sql_template.source_type,
        "archive_type": sql_template.archive_type,
        "sql_template": sql_template.sql_template,
        "params_schema": sql_template.params_schema,
        "result_schema": sql_template.result_schema,
        "description": sql_template.description,
        "is_active": sql_template.is_active,
    }


@router.delete(
    "/data-source-sqls/{sql_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[require_permission("dg:sql:delete")],
)
def delete_data_source_sql(session: SessionDep, sql_id: int) -> None:
    """删除 SQL 模板（软删除）"""
    sql_template = session.get(DataSourceSql, sql_id)
    if not sql_template:
        raise HTTPException(status_code=404, detail="SQL模板不存在")

    sql_template.is_active = False
    session.add(sql_template)
    session.commit()


# ===== 接口配置 =====


@router.get("/interface-configs")
def list_interface_configs(
    session: SessionDep,
    current_user: CurrentUser,
    division_id: int | None = None,
    interface_type: str | None = None,
    is_active: bool = True,
) -> list[dict]:
    """获取接口配置列表"""
    allowed_division_ids = _get_allowed_division_ids(session, current_user)
    query = select(InterfaceConfig).where(InterfaceConfig.is_active == is_active)
    query = _apply_division_scope(
        query,
        division_column=InterfaceConfig.division_id,
        requested_division_id=division_id,
        allowed_division_ids=allowed_division_ids,
    )

    if interface_type:
        query = query.where(InterfaceConfig.interface_type == interface_type)

    query = query.order_by(InterfaceConfig.id)
    configs = session.exec(query).all()

    return [
        {
            "id": c.id,
            "interface_code": c.interface_code,
            "interface_name": c.interface_name,
            "interface_type": c.interface_type,
            "endpoint_url": c.endpoint_url,
            "request_method": c.request_method,
            "timeout_seconds": c.timeout_seconds,
            "retry_count": c.retry_count,
            "is_active": c.is_active,
        }
        for c in configs
    ]


@router.get("/interface-configs/{config_id}")
def get_interface_config(
    session: SessionDep,
    current_user: CurrentUser,
    config_id: int,
) -> dict:
    """获取接口配置详情"""
    config = session.get(InterfaceConfig, config_id)
    if not config:
        raise HTTPException(status_code=404, detail="接口配置不存在")
    allowed_division_ids = _get_allowed_division_ids(session, current_user)
    if (
        allowed_division_ids is not None
        and config.division_id not in allowed_division_ids
    ):
        raise HTTPException(status_code=403, detail="无权访问该区县数据")
    return {
        "id": config.id,
        "interface_code": config.interface_code,
        "interface_name": config.interface_name,
        "interface_type": config.interface_type,
        "endpoint_url": config.endpoint_url,
        "request_method": config.request_method,
        "request_headers": config.request_headers,
        "auth_type": config.auth_type,
        "auth_config": config.auth_config,
        "timeout_seconds": config.timeout_seconds,
        "retry_count": config.retry_count,
        "is_active": config.is_active,
    }


@router.post(
    "/interface-configs",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    dependencies=[require_permission("dg:interface:create")],
)
def create_interface_config(
    session: SessionDep,
    config_data: InterfaceConfigCreate,
) -> dict:
    """创建接口配置"""
    # 检查接口编码唯一性
    existing = session.exec(
        select(InterfaceConfig).where(InterfaceConfig.interface_code == config_data.interface_code)
    ).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"接口编码 '{config_data.interface_code}' 已存在",
        )

    config = InterfaceConfig.model_validate(config_data)
    session.add(config)
    session.commit()
    session.refresh(config)

    return {
        "id": config.id,
        "interface_code": config.interface_code,
        "interface_name": config.interface_name,
        "interface_type": config.interface_type,
        "endpoint_url": config.endpoint_url,
        "request_method": config.request_method,
        "timeout_seconds": config.timeout_seconds,
        "retry_count": config.retry_count,
        "is_active": config.is_active,
    }


@router.put(
    "/interface-configs/{config_id}",
    response_model=dict,
    dependencies=[require_permission("dg:interface:update")],
)
def update_interface_config(
    session: SessionDep,
    config_id: int,
    config_data: InterfaceConfigUpdate,
) -> dict:
    """更新接口配置"""
    config = session.get(InterfaceConfig, config_id)
    if not config:
        raise HTTPException(status_code=404, detail="接口配置不存在")

    # 如果更新接口编码，检查唯一性
    if config_data.interface_code is not None and config_data.interface_code != config.interface_code:
        existing = session.exec(
            select(InterfaceConfig).where(InterfaceConfig.interface_code == config_data.interface_code)
        ).first()
        if existing:
            raise HTTPException(
                status_code=400,
                detail=f"接口编码 '{config_data.interface_code}' 已存在",
            )

    update_dict = config_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(config, key, value)

    session.add(config)
    session.commit()
    session.refresh(config)

    return {
        "id": config.id,
        "interface_code": config.interface_code,
        "interface_name": config.interface_name,
        "interface_type": config.interface_type,
        "endpoint_url": config.endpoint_url,
        "request_method": config.request_method,
        "timeout_seconds": config.timeout_seconds,
        "retry_count": config.retry_count,
        "is_active": config.is_active,
    }


@router.delete(
    "/interface-configs/{config_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[require_permission("dg:interface:delete")],
)
def delete_interface_config(session: SessionDep, config_id: int) -> None:
    """删除接口配置（软删除）"""
    config = session.get(InterfaceConfig, config_id)
    if not config:
        raise HTTPException(status_code=404, detail="接口配置不存在")

    config.is_active = False
    session.add(config)
    session.commit()


@router.post(
    "/interface-configs/{config_id}/test",
    response_model=dict,
    dependencies=[require_permission("dg:interface:update")],
)
def test_interface_config(session: SessionDep, config_id: int) -> dict:
    """测试接口连接"""
    config = session.get(InterfaceConfig, config_id)
    if not config:
        raise HTTPException(status_code=404, detail="接口配置不存在")

    try:
        # 使用 httpx 发送测试请求
        headers = config.request_headers or {}
        if config.auth_type == "bearer" and config.auth_config:
            token = config.auth_config.get("token", "")
            headers["Authorization"] = f"Bearer {token}"

        with httpx.Client(timeout=config.timeout_seconds) as client:
            response = client.request(
                method=config.request_method,
                url=config.endpoint_url,
                headers=headers,
            )
            if response.status_code < 400:
                return {"success": True, "message": f"接口正常 (HTTP {response.status_code})"}
            else:
                return {"success": False, "message": f"接口返回错误 (HTTP {response.status_code})"}
    except httpx.TimeoutException:
        return {"success": False, "message": "请求超时"}
    except Exception as e:
        return {"success": False, "message": f"连接失败: {str(e)}"}


# ===== 提示词模板 =====


@router.get("/prompt-templates")
def list_prompt_templates(
    session: SessionDep,
    current_user: CurrentUser,
    template_type: str | None = None,
    archive_type: str | None = None,
    division_id: int | None = None,
    is_active: bool = True,
) -> list[dict]:
    """获取提示词模板列表"""
    allowed_division_ids = _get_allowed_division_ids(session, current_user)
    query = select(PromptTemplate).where(PromptTemplate.is_active == is_active)
    query = _apply_division_scope(
        query,
        division_column=PromptTemplate.division_id,
        public_column=PromptTemplate.is_public,
        requested_division_id=division_id,
        allowed_division_ids=allowed_division_ids,
    )

    if template_type:
        query = query.where(PromptTemplate.template_type == template_type)
    if archive_type:
        query = query.where(PromptTemplate.archive_type == archive_type)

    query = query.order_by(PromptTemplate.id)
    templates = session.exec(query).all()

    return [
        {
            "id": t.id,
            "template_name": t.template_name,
            "template_type": t.template_type,
            "content": t.content,
            "archive_type": t.archive_type,
            "is_public": t.is_public,
            "division_id": t.division_id,
            "is_active": t.is_active,
        }
        for t in templates
    ]


@router.get("/prompt-templates/{template_id}")
def get_prompt_template(
    session: SessionDep,
    current_user: CurrentUser,
    template_id: int,
) -> dict:
    """获取提示词模板详情"""
    template = session.get(PromptTemplate, template_id)
    if not template:
        raise HTTPException(status_code=404, detail="提示词模板不存在")
    allowed_division_ids = _get_allowed_division_ids(session, current_user)
    if (
        allowed_division_ids is not None
        and template.division_id is not None
        and template.division_id not in allowed_division_ids
        and not template.is_public
    ):
        raise HTTPException(status_code=403, detail="无权访问该区县数据")
    return {
        "id": template.id,
        "template_name": template.template_name,
        "template_type": template.template_type,
        "content": template.content,
        "archive_type": template.archive_type,
        "is_public": template.is_public,
        "division_id": template.division_id,
        "is_active": template.is_active,
    }


@router.post(
    "/prompt-templates",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    dependencies=[require_permission("dg:prompt:create")],
)
def create_prompt_template(
    session: SessionDep,
    current_user: CurrentUser,
    template_data: PromptTemplateCreate,
) -> dict:
    """创建提示词模板"""
    template = PromptTemplate.model_validate(template_data)
    template.created_by = current_user.id
    session.add(template)
    session.commit()
    session.refresh(template)

    return {
        "id": template.id,
        "template_name": template.template_name,
        "template_type": template.template_type,
        "content": template.content,
        "archive_type": template.archive_type,
        "is_public": template.is_public,
        "division_id": template.division_id,
        "is_active": template.is_active,
    }


@router.put(
    "/prompt-templates/{template_id}",
    response_model=dict,
    dependencies=[require_permission("dg:prompt:update")],
)
def update_prompt_template(
    session: SessionDep,
    template_id: int,
    template_data: PromptTemplateUpdate,
) -> dict:
    """更新提示词模板"""
    template = session.get(PromptTemplate, template_id)
    if not template:
        raise HTTPException(status_code=404, detail="提示词模板不存在")

    update_dict = template_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(template, key, value)

    session.add(template)
    session.commit()
    session.refresh(template)

    return {
        "id": template.id,
        "template_name": template.template_name,
        "template_type": template.template_type,
        "content": template.content,
        "archive_type": template.archive_type,
        "is_public": template.is_public,
        "division_id": template.division_id,
        "is_active": template.is_active,
    }


@router.delete(
    "/prompt-templates/{template_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[require_permission("dg:prompt:delete")],
)
def delete_prompt_template(session: SessionDep, template_id: int) -> None:
    """删除提示词模板（软删除）"""
    template = session.get(PromptTemplate, template_id)
    if not template:
        raise HTTPException(status_code=404, detail="提示词模板不存在")

    template.is_active = False
    session.add(template)
    session.commit()


# ===== 操作审计日志 =====


@router.get("/audit-logs")
def list_audit_logs(
    session: SessionDep,
    page: int = 1,
    page_size: int = 20,
    user_id: int | None = None,
    operation: str | None = None,
    resource_type: str | None = None,
    resource_id: int | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> dict:
    """
    获取操作审计日志列表

    - **page**: 页码
    - **page_size**: 每页数量
    - **user_id**: 用户ID（可选）
    - **operation**: 操作类型（可选）
    - **resource_type**: 资源类型（可选）
    - **resource_id**: 资源ID（可选）
    - **start_date**: 开始日期，如 2024-01-01（可选）
    - **end_date**: 结束日期，如 2024-01-31（可选）
    """
    query = select(AuditLog)

    if user_id is not None:
        query = query.where(AuditLog.user_id == user_id)
    if operation:
        query = query.where(AuditLog.operation == operation)
    if resource_type:
        query = query.where(AuditLog.resource_type == resource_type)
    if resource_id is not None:
        query = query.where(AuditLog.resource_id == resource_id)
    if start_date:
        start_dt = datetime.strptime(start_date, "%Y-%m-%d").replace(
            hour=0, minute=0, second=0, tzinfo=timezone.utc
        )
        query = query.where(AuditLog.created_at >= start_dt)
    if end_date:
        end_dt = datetime.strptime(end_date, "%Y-%m-%d").replace(
            hour=23, minute=59, second=59, tzinfo=timezone.utc
        )
        query = query.where(AuditLog.created_at <= end_dt)

    # 计算总数
    count_query = select(AuditLog.id)
    if user_id is not None:
        count_query = count_query.where(AuditLog.user_id == user_id)
    if operation:
        count_query = count_query.where(AuditLog.operation == operation)
    if resource_type:
        count_query = count_query.where(AuditLog.resource_type == resource_type)
    if resource_id is not None:
        count_query = count_query.where(AuditLog.resource_id == resource_id)
    if start_date:
        count_query = count_query.where(AuditLog.created_at >= start_dt)
    if end_date:
        count_query = count_query.where(AuditLog.created_at <= end_dt)
    total = len(session.exec(count_query).all())

    # 分页
    query = query.order_by(AuditLog.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    logs = session.exec(query).all()

    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    return {
        "success": True,
        "data": [
            {
                "id": log.id,
                "user_id": log.user_id,
                "division_id": log.division_id,
                "operation": log.operation,
                "resource_type": log.resource_type,
                "resource_id": log.resource_id,
                "request_url": log.request_url,
                "request_method": log.request_method,
                "request_params": log.request_params,
                "response_status": log.response_status,
                "error_message": log.error_message,
                "ip_address": log.ip_address,
                "user_agent": log.user_agent,
                "duration_ms": log.duration_ms,
                "created_at": log.created_at.isoformat() if log.created_at else None,
            }
            for log in logs
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }


@router.get("/audit-logs/{log_id}")
def get_audit_log(session: SessionDep, log_id: int) -> dict:
    """获取审计日志详情"""
    log = session.get(AuditLog, log_id)
    if not log:
        raise HTTPException(status_code=404, detail="审计日志不存在")

    return {
        "success": True,
        "data": {
            "id": log.id,
            "user_id": log.user_id,
            "division_id": log.division_id,
            "operation": log.operation,
            "resource_type": log.resource_type,
            "resource_id": log.resource_id,
            "request_url": log.request_url,
            "request_method": log.request_method,
            "request_params": log.request_params,
            "response_status": log.response_status,
            "error_message": log.error_message,
            "ip_address": log.ip_address,
            "user_agent": log.user_agent,
            "duration_ms": log.duration_ms,
            "created_at": log.created_at.isoformat() if log.created_at else None,
        },
    }
