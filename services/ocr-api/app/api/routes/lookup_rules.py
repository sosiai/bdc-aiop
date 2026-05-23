"""
OCR 标准值回查规则 API 路由
"""

from fastapi import APIRouter, HTTPException, Query, status

from app import crud
from app.api.deps import CurrentUserInfo, DBSession
from app.schemas import (
    MessageResponse,
    OcrLookupRuleCreate,
    OcrLookupRuleResponse,
    OcrLookupRuleUpdate,
    PaginatedResponse,
)

router = APIRouter(prefix="/dg/ocr/lookup-rules", tags=["OCR Lookup Rules"])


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


def _validate_rule_payload(payload: dict) -> None:
    field_scope = payload.get("field_scope")
    field_key = payload.get("field_key")
    business_field_id = payload.get("business_field_id")
    if field_scope == "field" and not field_key:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="field_scope=field 时 field_key 必填",
        )
    if field_scope == "union" and not business_field_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="field_scope=union 时 business_field_id 必填",
        )


@router.post("", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def create_lookup_rule(
    session: DBSession,
    rule_data: OcrLookupRuleCreate,
    user_info: CurrentUserInfo,
) -> MessageResponse:
    division_ids = user_info.get("division_ids")
    payload = rule_data.model_dump()
    _ensure_division_access(payload.get("division_id"), division_ids)
    _validate_rule_payload(payload)
    rule = await crud.create_ocr_lookup_rule(session, payload)
    return MessageResponse(
        success=True,
        message="OCR 回查规则创建成功",
        data={"lookup_rule_id": str(rule.id)},
    )


@router.get("", response_model=PaginatedResponse)
async def list_lookup_rules(
    session: DBSession,
    user_info: CurrentUserInfo,
    field_scope: str | None = Query(None, pattern="^(field|union)$"),
    archive_type: str | None = None,
    page: int = 1,
    page_size: int = 20,
    division_id: int | None = Query(None),
) -> PaginatedResponse:
    division_ids = user_info.get("division_ids")
    _ensure_division_access(division_id, division_ids)
    skip = (page - 1) * page_size
    rules, total = await crud.get_ocr_lookup_rules(
        session,
        skip=skip,
        limit=page_size,
        field_scope=field_scope,
        archive_type=archive_type,
        division_ids=[division_id] if division_id is not None else division_ids,
    )
    return PaginatedResponse(
        success=True,
        data=[OcrLookupRuleResponse.model_validate(rule) for rule in rules],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if page_size else 0,
    )


@router.get("/{rule_id}", response_model=OcrLookupRuleResponse)
async def get_lookup_rule(
    session: DBSession,
    rule_id: int,
    user_info: CurrentUserInfo,
) -> OcrLookupRuleResponse:
    rule = await crud.get_ocr_lookup_rule(session, rule_id)
    if not rule:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="OCR 回查规则不存在")
    _ensure_division_access(rule.division_id, user_info.get("division_ids"))
    return OcrLookupRuleResponse.model_validate(rule)


@router.put("/{rule_id}", response_model=MessageResponse)
async def update_lookup_rule(
    session: DBSession,
    rule_id: int,
    rule_data: OcrLookupRuleUpdate,
    user_info: CurrentUserInfo,
) -> MessageResponse:
    rule = await crud.get_ocr_lookup_rule(session, rule_id)
    if not rule:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="OCR 回查规则不存在")
    _ensure_division_access(rule.division_id, user_info.get("division_ids"))
    payload = rule_data.model_dump(exclude_unset=True)
    merged = {
        "field_scope": rule.field_scope,
        "field_key": payload.get("field_key", rule.field_key),
        "business_field_id": payload.get("business_field_id", rule.business_field_id),
    }
    _validate_rule_payload(merged)
    updated_rule = await crud.update_ocr_lookup_rule(session, rule_id, payload)
    return MessageResponse(
        success=True,
        message="OCR 回查规则更新成功",
        data={"lookup_rule_id": str(updated_rule.id)} if updated_rule else None,
    )
