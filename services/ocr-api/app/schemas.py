"""
OCR API Pydantic Schemas
"""
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.models import (
    ModelProvider,
    SatisfactionRating,
    SubtaskStatus,
    TaskStatus,
    TaskType,
    TemplateStatus,
    VersionChangeType,
)


# ===== 模板相关 Schemas =====


class OcrReturnFieldCreate(BaseModel):
    """OCR返回字段创建"""

    label: str = Field(max_length=100)
    json_key: str = Field(max_length=100)
    priority: int = Field(default=1, ge=1)
    division_id: int = Field(default=0, ge=0)


class OcrReturnFieldResponse(BaseModel):
    """OCR返回字段响应"""

    id: int
    label: str
    json_key: str
    priority: int
    division_id: int


class TemplateFieldCreate(BaseModel):
    """模板字段创建"""

    business_field_id: str = Field(max_length=100)
    business_field_name: str = Field(max_length=100)
    field_type: str = Field(max_length=50)
    field_priority: int = Field(default=1, ge=1)
    archive_type_priority: int = Field(default=1, ge=1)
    description: str | None = None
    enum_values: list[str] | None = None
    division_id: int = Field(default=0, ge=0)
    return_fields: list[OcrReturnFieldCreate] = Field(default_factory=list)


class TemplateFieldResponse(BaseModel):
    """模板字段响应"""

    id: int
    business_field_id: str
    business_field_name: str
    field_type: str
    field_priority: int
    archive_type_priority: int
    description: str | None
    enum_values: list[str] | None
    division_id: int
    return_fields: list[OcrReturnFieldResponse]


class TemplateVersionCreate(BaseModel):
    """模板版本创建"""

    change_type: VersionChangeType
    change_description: str | None = None
    system_prompt: str | None = None
    user_prompt: str | None = None
    output_schema: dict[str, Any] | None = None
    division_id: int = Field(default=0, ge=0)
    fields: list[TemplateFieldCreate] = Field(default_factory=list)


class TemplateVersionResponse(BaseModel):
    """模板版本响应"""

    id: int
    version: str
    change_type: VersionChangeType
    change_description: str | None
    is_active: bool
    system_prompt: str | None
    user_prompt: str | None
    output_schema: dict[str, Any] | None
    division_id: int
    created_at: datetime


class OcrTemplateCreate(BaseModel):
    """OCR模板创建"""

    name: str = Field(max_length=255)
    archive_type: str = Field(max_length=100)
    archive_id: int | None = None  # 关联的档案ID
    description: str | None = None
    model_name: str = Field(default="qwen2-vl", max_length=100)
    model_provider: ModelProvider = Field(default=ModelProvider.OLLAMA)
    system_prompt: str | None = None
    user_prompt: str | None = None
    output_schema: dict[str, Any] | None = None
    division_id: int | None = None
    workflow_id: str | None = Field(default=None, max_length=100)  # 测绘院大模型流程ID
    version: TemplateVersionCreate | None = None


class OcrTemplateUpdate(BaseModel):
    """OCR模板更新"""

    name: str | None = Field(default=None, max_length=255)
    archive_type: str | None = Field(default=None, max_length=100)
    archive_id: int | None = None  # 关联的档案ID
    description: str | None = None
    model_name: str | None = Field(default=None, max_length=100)
    model_provider: ModelProvider | None = None
    system_prompt: str | None = None
    user_prompt: str | None = None
    output_schema: dict[str, Any] | None = None
    workflow_id: str | None = Field(default=None, max_length=100)  # 测绘院大模型流程ID
    change_description: str | None = None


class OcrTemplateResponse(BaseModel):
    """OCR模板响应"""

    id: int
    name: str
    archive_type: str
    archive_id: int | None  # 关联的档案ID
    batch_id: int | None  # 关联档案的批次ID
    batch_name: str | None  # 关联档案的批次名称
    description: str | None
    model_name: str
    model_provider: ModelProvider
    status: TemplateStatus
    current_version: int
    division_id: int | None
    created_at: datetime
    updated_at: datetime


class OcrTemplateDetailResponse(OcrTemplateResponse):
    """OCR模板详情响应"""

    system_prompt: str | None
    user_prompt: str | None
    output_schema: dict[str, Any] | None
    versions: list[TemplateVersionResponse]


# ===== 任务相关 Schemas =====


class OcrTaskCreate(BaseModel):
    """OCR任务创建"""

    task_type: TaskType = TaskType.BATCH
    priority: str = Field(default="NORMAL", pattern="^(HIGH|NORMAL|LOW)$")
    template_id: int
    batch_id: int | None = None
    archive_ids: list[int] | None = None  # 指定档案ID列表，为空则处理整个批次
    description: str | None = None
    division_id: int | None = None
    concurrency: int = Field(default=5, ge=1, le=50, description="任务并发数，限制同时处理的子任务数")


class OcrPipelineCreate(BaseModel):
    """OCR 全链路编排任务创建"""

    archive_id: int
    template_id: int | None = None
    priority: str = Field(default="NORMAL", pattern="^(HIGH|NORMAL|LOW)$")
    division_id: int | None = None
    preprocess_first: bool = True
    preprocess_force: bool = False
    preprocess_type: str = Field(default="all", pattern="^(all|pdf_to_image|image_compress)$")
    allow_reentry: bool = False
    description: str | None = None
    concurrency: int = Field(default=5, ge=1, le=50)


class OcrBatchPipelineCreate(BaseModel):
    """按批次创建 OCR 全链路编排任务"""

    batch_id: int
    template_id: int | None = None
    priority: str = Field(default="NORMAL", pattern="^(HIGH|NORMAL|LOW)$")
    division_id: int | None = None
    preprocess_first: bool = True
    preprocess_force: bool = False
    preprocess_type: str = Field(default="all", pattern="^(all|pdf_to_image|image_compress)$")
    allow_reentry: bool = False
    concurrency: int = Field(default=5, ge=1, le=50)
    description: str | None = None


class OcrTaskResponse(BaseModel):
    """OCR任务响应"""

    id: int
    task_no: str | None
    task_type: TaskType
    priority: str
    status: TaskStatus
    template_id: int | None
    batch_id: int | None
    total_count: int
    completed_count: int
    failed_count: int
    progress: float
    description: str | None
    division_id: int | None
    created_by: int | None
    concurrency: int = 5
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None


class OcrSubtaskResponse(BaseModel):
    """OCR子任务响应"""

    id: int
    task_id: int
    subtask_no: str | None
    business_id: str | None
    archive_id: int | None
    archive_type: str | None
    division_id: int
    template_version_id: int | None
    status: SubtaskStatus
    retry_count: int
    error_message: str | None
    queue_name: str | None
    message_id: str | None
    processing_time_ms: int | None
    legacy_task_status: int | None = None
    file_id: int | None = None
    file_pageno: int = 1
    file_name: str | None = None
    file_type: int | None = None
    file_pagecount: int | None = None
    ocr_image_type: str | None = None
    cred_id: int | None = None
    cred_name: str | None = None
    datasource: str | None = None
    main_type_name: str | None = None
    subtype_id: int | None = None
    subtype_name: str | None = None
    is_valid: bool = True
    dyid: str | None = None
    imgno: str | None = None
    img_uuids: str | None = None
    batch_no: str | None = None
    img_batch: int = 1
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None


class OcrResultResponse(BaseModel):
    """OCR原始结果响应"""

    id: int
    subtask_id: int
    business_id: str
    business_type: str
    division_id: int
    archive_id: int | None
    archive_type: str
    archive_file_uuids: dict | None
    archive_code: str | None
    ocr_template_id: int | None
    ocr_result_json: dict[str, Any]
    bizid: str | None = None
    dyid: str | None = None
    img_type: str | None = None
    imgno: str | None = None
    datasource: str | None = None
    img_urls: str | None = None
    img_urls_n: str | None = None
    batch_no: str | None = None
    is_processed: int = 0
    img_ids: str | None = None
    img_uuids: str | None = None
    img_batch: int = 1
    parse_status: str
    parse_error: str | None
    lookup_status: str = "pending"
    lookup_error: str | None = None
    lookup_started_at: datetime | None = None
    lookup_completed_at: datetime | None = None
    audit_status: str
    audit_type: str
    audit_rule: str | None
    audited_by: int | None
    audited_at: datetime | None
    audit_comment: str | None
    is_synced: bool
    synced_at: datetime | None
    sync_fail_reason: str | None
    created_at: datetime


class OcrResultFieldResponse(BaseModel):
    """OCR结果字段响应"""

    id: int
    ocr_result_id: int
    field_key: str
    field_category: str
    field_path: str | None
    source_name: str | None
    field_order: int
    field_type: str
    # 字段类型分类（来自 bdc_ocr_v1.7）：1=房屋信息, 2=权利人信息, 3=权证及业务信息
    field_type_class: int | None = None
    # 选择状态：0=未选, 1=最优, 2=同档案类型重复项
    is_select: int = 0
    division_id: int
    field_value: str | None
    field_value_result: str | None = None
    field_confidence: float | None
    field_bbox: list[float] | None
    field_page: int | None
    business_id: str | None = None
    bizid: str | None = None
    img_type: str | None = None
    img_type_name: str | None = None
    imgno: str | None = None
    dyid: str | None = None
    img_batch: int = 1
    img_order: int = 1
    img_uuids: str | None = None
    img_file_name: str | None = None
    img_width: int = 0
    img_height: int = 0
    bbox_x1: int = 0
    bbox_y1: int = 0
    bbox_x2: int = 0
    bbox_y2: int = 0
    page: int = 1
    field_type_name: str | None = None
    ori_field_value: str | None = None
    check_status: int = 0
    check_remark: str | None = None
    sync_status: int = 0
    is_processed: int = 0
    is_same: int = 0
    datasource: str | None = None
    batch_no: str | None = None
    parent_key: str | None
    line_index: int
    audit_status: str
    audit_decision: str | None
    field_corrected_value: str | None
    audited_by: int | None
    audited_at: datetime | None
    audit_comment: str | None
    review_status: str
    review_result: str | None
    issue_category: str | None
    issue_subcategory: str | None
    review_note: str | None
    reviewed_by: int | None
    reviewed_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class OcrResultUnionResponse(BaseModel):
    """OCR结果合并响应"""

    id: int
    ocr_result_id: int
    business_id: str
    business_type: str | None
    division_id: int
    archive_id: int | None
    archive_type: str | None
    ocr_template_id: int | None
    business_field_id: str
    business_field_name: str
    field_value: str | None
    field_value_result: str | None = None
    field_confidence: float | None
    source_field_key: str | None
    source_values: dict | None
    ori_field_value: str | None = None
    is_same: int = 0
    sync_status: int = 0
    sync_fail_reason: str | None = None
    selected_field_id: int | None = None
    img_type: str | None = None
    imgno: str | None = None
    dyid: str | None = None
    audit_status: str
    audited_by: int | None
    audited_at: datetime | None
    field_corrected_value: str | None
    audit_comment: str | None
    review_status: str
    review_result: str | None
    issue_category: str | None
    issue_subcategory: str | None
    review_note: str | None
    reviewed_by: int | None
    reviewed_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class OcrLookupRuleCreate(BaseModel):
    """OCR 标准值回查规则创建"""

    name: str = Field(max_length=100)
    field_scope: str = Field(pattern="^(field|union)$")
    field_key: str | None = Field(default=None, max_length=100)
    business_field_id: str | None = Field(default=None, max_length=100)
    archive_type: str | None = Field(default=None, max_length=50)
    division_id: int | None = Field(default=None, ge=0)
    data_source_id: int = Field(gt=0)
    lookup_table: str = Field(max_length=255)
    lookup_field: str = Field(max_length=100)
    lookup_key_column: str = Field(max_length=100)
    lookup_key_source: str = Field(pattern="^(business_id|bizid|dyid|imgno|archive_id)$")
    key_type: str = Field(default="string", pattern="^(string|number)$")
    compare_type: str = Field(default="exact", pattern="^(exact|date|contains|enum)$")
    compare_config: dict[str, Any] | None = None
    priority: int = Field(default=1, ge=1)
    is_active: bool = True


class OcrLookupRuleUpdate(BaseModel):
    """OCR 标准值回查规则更新"""

    name: str | None = Field(default=None, max_length=100)
    field_key: str | None = Field(default=None, max_length=100)
    business_field_id: str | None = Field(default=None, max_length=100)
    archive_type: str | None = Field(default=None, max_length=50)
    division_id: int | None = Field(default=None, ge=0)
    data_source_id: int | None = Field(default=None, gt=0)
    lookup_table: str | None = Field(default=None, max_length=255)
    lookup_field: str | None = Field(default=None, max_length=100)
    lookup_key_column: str | None = Field(default=None, max_length=100)
    lookup_key_source: str | None = Field(default=None, pattern="^(business_id|bizid|dyid|imgno|archive_id)$")
    key_type: str | None = Field(default=None, pattern="^(string|number)$")
    compare_type: str | None = Field(default=None, pattern="^(exact|date|contains|enum)$")
    compare_config: dict[str, Any] | None = None
    priority: int | None = Field(default=None, ge=1)
    is_active: bool | None = None


class OcrLookupRuleResponse(BaseModel):
    """OCR 标准值回查规则响应"""

    id: int
    name: str
    field_scope: str
    field_key: str | None
    business_field_id: str | None
    archive_type: str | None
    division_id: int | None
    data_source_id: int
    lookup_table: str
    lookup_field: str
    lookup_key_column: str
    lookup_key_source: str
    key_type: str
    compare_type: str
    compare_config: dict[str, Any] | None
    priority: int
    is_active: bool
    created_at: datetime | None
    updated_at: datetime | None

    model_config = {"from_attributes": True}


class OcrLookupBatchRetryRequest(BaseModel):
    """批量重试标准值回查"""

    result_ids: list[int] = Field(default_factory=list)
    limit: int = Field(default=50, ge=1, le=500)
    include_failed: bool = True


class ReviewWorkbenchOptionResponse(BaseModel):
    """审阅工作台筛选项"""

    value: int | str
    label: str
    total_count: int = 0
    completed_count: int = 0


class ReviewWorkbenchFileResponse(BaseModel):
    """审阅工作台文件预览"""

    file_id: int
    file_name: str
    file_path: str | None
    preview_url: str
    page_number: int


class ReviewWorkbenchFieldResponse(OcrResultFieldResponse):
    """审阅工作台字段响应"""

    pass


class ReviewWorkbenchBusinessResponse(BaseModel):
    """审阅工作台业务响应"""

    result_id: int
    task_id: int
    subtask_id: int
    batch_id: int | None
    batch_name: str
    archive_type: str
    business_id: str
    business_no: str
    archive_id: int | None
    archive_code: str | None
    archive_title: str | None
    owner: str | None
    pages: int
    workflow_state: str
    total_fields: int
    confirmed_fields: int
    rejected_fields: int
    uncertain_fields: int
    pending_fields: int
    review_rate: float
    raw_json: dict[str, Any] | None
    file_previews: list[ReviewWorkbenchFileResponse] = Field(default_factory=list)
    fields: list[ReviewWorkbenchFieldResponse] = Field(default_factory=list)


class ReviewWorkbenchFieldUpdateRequest(BaseModel):
    """审阅工作台字段更新"""

    field_id: int
    review_status: str = Field(pattern="^(pending|confirmed|rejected|uncertain)$")
    review_result: str | None = Field(default=None)
    issue_category: str | None = None
    issue_subcategory: str | None = None
    review_note: str | None = None
    field_corrected_value: str | None = None


class ReviewWorkbenchBatchUpdateRequest(BaseModel):
    """审阅工作台批量提交"""

    fields: list[ReviewWorkbenchFieldUpdateRequest] = Field(default_factory=list)


class ReviewWorkbenchOptionsResponse(BaseModel):
    """审阅工作台筛选选项"""

    batch_options: list[ReviewWorkbenchOptionResponse] = Field(default_factory=list)
    archive_type_options: list[ReviewWorkbenchOptionResponse] = Field(default_factory=list)


class TemplateFieldMappingCreate(BaseModel):
    """模板字段映射创建"""

    source_field_key: str = Field(max_length=100)
    priority: int = Field(default=1, ge=1)
    mapping_type: str = Field(default="direct", max_length=20)
    transform_rule: dict | None = None
    division_id: int = Field(default=0, ge=0)


class TemplateFieldMappingResponse(BaseModel):
    """模板字段映射响应"""

    id: int
    template_field_id: int
    source_field_key: str
    priority: int
    mapping_type: str
    transform_rule: dict | None
    division_id: int
    created_at: datetime


class SubtaskResultRequest(BaseModel):
    """Worker 回调子任务结果"""

    status: str = Field(..., description="处理状态 SUCCESS/FAILED")
    result_json: dict[str, Any] | None = Field(default=None, description="OCR 结果 JSON")
    error_message: str | None = Field(default=None, description="错误信息")
    processing_time_ms: int | None = Field(default=None, description="处理耗时(ms)")


class SubtaskResultResponse(BaseModel):
    """子任务结果响应"""

    success: bool
    message: str
    task_status: str | None = None
    task_progress: float | None = None


class OcrTaskDetailResponse(OcrTaskResponse):
    """OCR任务详情响应"""

    template_name: str | None = None
    batch_name: str | None = None
    archive_type: str | None = None
    archive_type_name: str | None = None
    subtasks: list[OcrSubtaskResponse] = []


class OcrSubtaskResultResponse(BaseModel):
    """子任务OCR解析结果响应"""

    subtask_id: int
    ocr_result_json: dict[str, Any] | None = None


# ===== 验证相关 Schemas =====


class TemplateValidationCreate(BaseModel):
    """模板验证创建"""

    template_id: int
    archive_id: int | None = None
    uploaded_files: list[bytes] | None = None  # 上传的文件内容
    division_id: int | None = None


class TemplateValidationResponse(BaseModel):
    """模板验证响应"""

    id: int
    template_id: int
    archive_id: int | None
    task_id: int | None
    status: str
    progress: float
    division_id: int | None
    ocr_result_json: dict[str, Any] | None
    satisfaction_rating: SatisfactionRating | None
    satisfaction_feedback: str | None
    validated_by: int | None
    created_at: datetime
    updated_at: datetime | None


class SatisfactionFeedbackCreate(BaseModel):
    """满意度反馈创建"""

    satisfaction_rating: SatisfactionRating
    satisfaction_feedback: str | None = Field(default=None, max_length=1000)
    validated_by: int | None = Field(default=None)


class ValidationResultResponse(BaseModel):
    """验证结果详情响应"""

    validation: TemplateValidationResponse
    task: "OcrTaskDetailResponse"
    subtask_results: list["OcrSubtaskResponse"]
    field_results: list["OcrResultResponse"]


# ===== 通用响应 =====


class MessageResponse(BaseModel):
    """通用消息响应"""

    success: bool = True
    message: str
    data: dict | None = None


class PaginatedResponse(BaseModel):
    """分页响应"""

    success: bool = True
    data: list
    total: int
    page: int
    page_size: int
    total_pages: int


# ===== 冲突相关 Schemas =====


class FieldConflictResponse(BaseModel):
    """字段冲突响应"""

    id: int
    subtask_id: int
    field_name: str
    conflict_values: list[dict[str, Any]] | None
    resolved_value: str | None
    resolution: str | None  # manual/auto
    created_at: datetime
    updated_at: datetime | None


class ConflictResolveRequest(BaseModel):
    """冲突解决请求"""

    resolved_value: str
    resolution: str = Field(default="manual", pattern="^(manual|auto)$")


class BatchConflictResolveRequest(BaseModel):
    """批量冲突解决请求"""

    conflicts: list[ConflictResolveRequest]


# ===== 统计相关 Schemas =====


class QueueBacklogItem(BaseModel):
    """队列积压情况"""

    high: int = 0  # 高优先级队列
    normal: int = 0  # 普通优先级队列
    low: int = 0  # 低优先级队列


class StatisticsOverviewResponse(BaseModel):
    """统计概览响应"""

    today_processed: int = 0  # 今日处理量
    today_total: int = 0  # 今日总任务数
    today_success_rate: float = 0.0  # 今日识别成功率
    avg_processing_time_ms: float = 0.0  # 平均处理时间(ms)
    pending_tasks: int = 0  # 待处理任务数
    processing_tasks: int = 0  # 处理中任务数
    completed_tasks: int = 0  # 已完成任务数
    failed_tasks: int = 0  # 失败任务数
    queue_backlog: QueueBacklogItem = Field(default_factory=QueueBacklogItem)  # 队列积压


class TaskTrendItem(BaseModel):
    """每日任务趋势"""

    date: str  # 日期 (YYYY-MM-DD)
    created_count: int  # 新建任务数
    completed_count: int  # 完成任务数
    success_count: int  # 成功任务数
    failed_count: int  # 失败任务数
    success_rate: float  # 成功率


class TaskTrendResponse(BaseModel):
    """任务趋势响应"""

    success: bool = True
    data: list[TaskTrendItem]


class ArchiveTypeStatsItem(BaseModel):
    """档案类型统计"""

    archive_type: str  # 档案类型
    total_count: int  # 总处理数
    success_count: int  # 成功数
    failed_count: int  # 失败数
    success_rate: float  # 成功率


class ArchiveTypeStatsResponse(BaseModel):
    """档案类型统计响应"""

    success: bool = True
    data: list[ArchiveTypeStatsItem]


# ===== 预警规则 Schemas =====


class AlertRuleBase(BaseModel):
    """预警规则基础字段"""

    rule_name: str = Field(max_length=100, description="规则名称")
    alert_type: str = Field(max_length=50, description="预警类型: SUCCESS_RATE/QUEUE_BACKLOG/PROCESSING_TIME")
    threshold_value: float = Field(description="阈值")
    threshold_period_minutes: int = Field(default=5, description="统计周期(分钟)")
    enabled: bool = Field(default=True, description="是否启用")
    division_id: int | None = Field(default=None, description="区县ID，NULL表示全局")
    notify_emails: str | None = Field(default=None, max_length=500, description="通知邮箱列表")
    description: str | None = Field(default=None, max_length=500, description="规则描述")


class AlertRuleCreate(AlertRuleBase):
    """创建预警规则请求"""

    pass


class AlertRuleUpdate(BaseModel):
    """更新预警规则请求"""

    rule_name: str | None = Field(default=None, max_length=100)
    alert_type: str | None = Field(default=None, max_length=50)
    threshold_value: float | None = None
    threshold_period_minutes: int | None = None
    enabled: bool | None = None
    division_id: int | None = None
    notify_emails: str | None = Field(default=None, max_length=500)
    description: str | None = Field(default=None, max_length=500)


class AlertRuleResponse(BaseModel):
    """预警规则响应"""

    id: int
    rule_name: str
    alert_type: str
    threshold_value: float
    threshold_period_minutes: int
    enabled: bool
    division_id: int | None
    notify_emails: str | None
    description: str | None
    created_at: datetime
    updated_at: datetime | None

    model_config = {"from_attributes": True}


class AlertRuleListResponse(BaseModel):
    """预警规则列表响应"""

    success: bool = True
    data: list[AlertRuleResponse]
    total: int


class AlertRecordResponse(BaseModel):
    """预警记录响应"""

    id: int
    rule_id: int | None
    alert_type: str
    trigger_value: float
    threshold_value: float
    message: str
    is_resolved: bool
    resolved_at: datetime | None
    resolved_by: int | None
    division_id: int | None
    created_at: datetime

    model_config = {"from_attributes": True}


class AlertRecordListResponse(BaseModel):
    """预警记录列表响应"""

    success: bool = True
    data: list[AlertRecordResponse]
    total: int
    page: int
    page_size: int


# ===== 提示词模板 Schemas =====


class PromptTemplateBase(BaseModel):
    """提示词模板基础字段"""

    name: str = Field(max_length=100)
    description: str | None = Field(default=None, max_length=500)
    system_prompt: str
    user_prompt: str | None = None
    category: str = Field(default="user", pattern="^(system|user)$")
    is_default: bool = Field(default=False)
    division_id: int | None = None


class PromptTemplateCreate(PromptTemplateBase):
    """创建提示词模板请求"""

    pass


class PromptTemplateUpdate(BaseModel):
    """更新提示词模板请求"""

    name: str | None = Field(default=None, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    system_prompt: str | None = None
    user_prompt: str | None = None
    category: str | None = Field(default=None, pattern="^(system|user)$")
    is_default: bool | None = None


class PromptTemplateResponse(BaseModel):
    """提示词模板响应"""

    id: int
    name: str
    description: str | None
    system_prompt: str
    user_prompt: str | None
    category: str
    is_default: bool
    division_id: int | None
    created_by: int | None
    created_at: datetime
    updated_at: datetime | None

    model_config = {"from_attributes": True}


class PromptTemplateListResponse(BaseModel):
    """提示词模板列表响应"""

    success: bool = True
    data: list[PromptTemplateResponse]
    total: int


# ===== 模板历史记录 Schemas =====


class OcrTemplateHistoryResponse(BaseModel):
    """模板历史记录响应"""

    id: int
    template_id: int
    action: str
    operator_id: int | None
    detail: str | None
    version: str | None
    division_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class OcrTemplateHistoryListResponse(BaseModel):
    """模板历史记录列表响应"""

    success: bool = True
    data: list[OcrTemplateHistoryResponse]
    total: int


# ===== 批次 OCR 统计 Schemas =====


class BatchOcrStatsItem(BaseModel):
    """单个批次的 OCR 阶段统计"""

    batch_id: int
    ocr_task_count: int = 0
    ocr_completed_count: int = 0
    ocr_subtask_total: int = 0
    ocr_subtask_completed: int = 0
    ocr_result_count: int = 0
    accuracy_rate: float | None = None


class BatchOcrStatsResponse(BaseModel):
    """批次 OCR 统计响应"""

    success: bool = True
    data: list[BatchOcrStatsItem]
