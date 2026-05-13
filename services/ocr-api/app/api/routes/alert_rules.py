"""
预警规则管理 API 路由
"""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import DBSession, CurrentUserInfo
from app.crud import (
    create_alert_record,
    create_alert_rule,
    delete_alert_rule,
    get_alert_record,
    get_alert_records,
    get_alert_rule,
    get_alert_rules,
    resolve_alert_record,
    update_alert_rule,
)
from app.schemas import (
    AlertRecordListResponse,
    AlertRecordResponse,
    AlertRuleCreate,
    AlertRuleListResponse,
    AlertRuleResponse,
    AlertRuleUpdate,
    MessageResponse,
)
from app.services.alert_notification import alert_notification_service

router = APIRouter(prefix="/dg/alerts", tags=["预警管理"])


def _ensure_division_access(
    requested_division_id: int | None,
    division_ids: list[int] | None,
) -> None:
    if requested_division_id is None or division_ids is None:
        return
    if requested_division_id not in division_ids:
        raise HTTPException(status_code=403, detail="无权访问该区县数据")


@router.get("/rules", response_model=AlertRuleListResponse)
async def list_alert_rules(
    session: DBSession,
    current_user: CurrentUserInfo,
    division_id: int | None = Query(None, description="区县ID"),
    enabled: bool | None = Query(None, description="是否启用"),
) -> AlertRuleListResponse:
    """获取预警规则列表"""
    division_ids = current_user.get("division_ids")
    _ensure_division_access(division_id, division_ids)
    rules = await get_alert_rules(
        session,
        division_id=division_id,
        enabled=enabled,
    )

    return AlertRuleListResponse(
        success=True,
        data=[AlertRuleResponse.model_validate(r) for r in rules],
        total=len(rules),
    )


@router.get("/rules/{rule_id}", response_model=AlertRuleResponse)
async def get_alert_rule_detail(
    session: DBSession,
    current_user: CurrentUserInfo,
    rule_id: int,
) -> AlertRuleResponse:
    """获取预警规则详情"""
    rule = await get_alert_rule(session, rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="预警规则不存在")

    return AlertRuleResponse.model_validate(rule)


@router.post(
    "/rules",
    response_model=AlertRuleResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_alert_rule_endpoint(
    session: DBSession,
    current_user: CurrentUserInfo,
    rule_data: AlertRuleCreate,
) -> AlertRuleResponse:
    """创建预警规则"""
    rule = await create_alert_rule(session, rule_data.model_dump())

    return AlertRuleResponse.model_validate(rule)


@router.put("/rules/{rule_id}", response_model=AlertRuleResponse)
async def update_alert_rule_endpoint(
    session: DBSession,
    current_user: CurrentUserInfo,
    rule_id: int,
    rule_data: AlertRuleUpdate,
) -> AlertRuleResponse:
    """更新预警规则"""
    rule = await update_alert_rule(session, rule_id, rule_data.model_dump(exclude_unset=True))
    if not rule:
        raise HTTPException(status_code=404, detail="预警规则不存在")

    return AlertRuleResponse.model_validate(rule)


@router.delete("/rules/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_alert_rule_endpoint(
    session: DBSession,
    current_user: CurrentUserInfo,
    rule_id: int,
) -> None:
    """删除预警规则"""
    success = await delete_alert_rule(session, rule_id)
    if not success:
        raise HTTPException(status_code=404, detail="预警规则不存在")


# ===== 预警记录 =====


@router.get("/records", response_model=AlertRecordListResponse)
async def list_alert_records(
    session: DBSession,
    current_user: CurrentUserInfo,
    division_id: int | None = Query(None, description="区县ID"),
    is_resolved: bool | None = Query(None, description="是否已解决"),
    alert_type: str | None = Query(None, description="预警类型"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
) -> AlertRecordListResponse:
    """获取预警记录列表"""
    division_ids = current_user.get("division_ids")
    _ensure_division_access(division_id, division_ids)
    records, total = await get_alert_records(
        session,
        division_id=division_id,
        is_resolved=is_resolved,
        alert_type=alert_type,
        page=page,
        page_size=page_size,
    )

    return AlertRecordListResponse(
        success=True,
        data=[AlertRecordResponse.model_validate(r) for r in records],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/records/{record_id}", response_model=AlertRecordResponse)
async def get_alert_record_detail(
    session: DBSession,
    current_user: CurrentUserInfo,
    record_id: int,
) -> AlertRecordResponse:
    """获取预警记录详情"""
    record = await get_alert_record(session, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="预警记录不存在")

    return AlertRecordResponse.model_validate(record)


@router.post("/records/{record_id}/resolve", response_model=AlertRecordResponse)
async def resolve_alert_record_endpoint(
    session: DBSession,
    current_user: CurrentUserInfo,
    record_id: int,
) -> AlertRecordResponse:
    """标记预警记录为已解决"""
    record = await resolve_alert_record(session, record_id, resolved_by=current_user.get("id"))
    if not record:
        raise HTTPException(status_code=404, detail="预警记录不存在")

    return AlertRecordResponse.model_validate(record)


# ===== 测试通知 =====


@router.post("/rules/{rule_id}/test-notify", response_model=MessageResponse)
async def test_alert_notification(
    session: DBSession,
    current_user: CurrentUserInfo,
    rule_id: int,
) -> MessageResponse:
    """发送测试预警通知"""
    rule = await get_alert_rule(session, rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="预警规则不存在")

    notify_emails = rule.notify_emails
    if not notify_emails:
        return MessageResponse(
            success=False,
            message="该规则未配置通知邮箱",
        )

    # 解析邮箱列表
    email_list = [e.strip() for e in notify_emails.split(",") if e.strip()]

    if not email_list:
        return MessageResponse(
            success=False,
            message="通知邮箱格式错误",
        )

    # 发送测试邮件
    results = await alert_notification_service.send_batch_alert_emails(
        emails=email_list,
        subject=f"【测试通知】{rule.rule_name}",
        html_content=f"""
        <html>
        <body>
            <h2>预警规则测试通知</h2>
            <p>这是一条来自预警规则 <strong>{rule.rule_name}</strong> 的测试消息。</p>
            <p>配置信息：</p>
            <ul>
                <li>预警类型：{rule.alert_type}</li>
                <li>触发条件：{rule.condition_expr}</li>
                <li>阈值：{rule.threshold}</li>
            </ul>
            <p>如果您收到此邮件，说明预警通知配置正确。</p>
        </body>
        </html>
        """,
    )

    success_count = sum(1 for v in results.values() if v)
    failed_emails = [e for e, v in results.items() if not v]

    if failed_emails:
        return MessageResponse(
            success=False,
            message=f"测试通知发送完成，成功 {success_count}/{len(email_list)} 个，失败: {', '.join(failed_emails)}",
        )

    return MessageResponse(
        success=True,
        message=f"测试通知已成功发送给 {success_count} 个邮箱",
    )
