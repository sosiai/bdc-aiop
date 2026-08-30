from datetime import datetime, timezone
from enum import Enum
from typing import Any

from sqlalchemy import JSON
from sqlalchemy.types import TypeDecorator
from sqlmodel import Field, Relationship, SQLModel


def get_datetime_utc() -> datetime:
    """返回 UTC 时间（timezone-naive，用于数据库存储）"""
    # PostgreSQL 使用 TIMESTAMP WITHOUT TIME ZONE，需要 naive datetime
    return datetime.utcnow()


# JSONType for sqlmodel
class JSONType(TypeDecorator):
    """JSON类型适配器"""

    impl = JSON
    cache_ok = True

    def process_result_value(self, value, dialect):
        if value is not None:
            return value
        return None


# ===== 共享用户模型 (用于外键引用，来自 main-api) =====
class User(SQLModel, table=True):
    """简化用户模型，仅用于外键引用"""
    __tablename__ = "bdc_user"

    id: int = Field(default=None, primary_key=True)
    email: str = Field(max_length=255)
    is_active: bool = Field(default=True)
    is_superuser: bool = Field(default=False)
    full_name: str | None = Field(default=None, max_length=255)


# ===== 共享档案模型 (用于外键引用，来自 archive-api) =====
class Archive(SQLModel, table=True):
    """简化档案模型，仅用于外键引用"""
    __tablename__ = "bdc_archive"

    id: int = Field(default=None, primary_key=True)
    business_id: str = Field(max_length=100)
    business_type: str = Field(max_length=50)
    division_id: int = Field(default=0)
    archive_type: str = Field(max_length=50)
    batch_id: int | None = Field(default=None)


class ArchiveType(SQLModel, table=True):
    """简化档案类型模型，仅用于主数据查询"""
    __tablename__ = "bdc_archive_type"

    id: int = Field(default=None, primary_key=True)
    type_code: str = Field(max_length=50)
    type_name: str = Field(max_length=100)
    sort_order: int = Field(default=0)
    is_public: bool = Field(default=False)
    division_id: int | None = Field(default=None)
    is_active: bool = Field(default=True)


class DataSourceBase(SQLModel):
    """共享数据源模型，用于 OCR 标准值回查"""

    name: str = Field(max_length=100)
    division_id: int | None = Field(default=None)
    is_public: bool = Field(default=False)
    db_type: str = Field(max_length=20)
    host: str = Field(max_length=255)
    port: int = Field(default=0)
    database_name: str = Field(max_length=100)
    username: str = Field(max_length=100)
    password_enc: str = Field(max_length=500)
    connection_url: str | None = Field(default=None, max_length=500)
    schema_name: str | None = Field(default=None, max_length=100)
    is_active: bool = Field(default=True)
    last_test_at: datetime | None = Field(default=None)
    last_test_status: str | None = Field(default=None, max_length=20)
    created_by: int | None = Field(default=None)
    fetch_url: str | None = Field(default=None, max_length=500)
    fetch_headers: dict[str, Any] | None = Field(default=None, sa_type=JSONType)
    fetch_cookies: str | None = Field(default=None, max_length=1000)
    fetch_timeout: int = Field(default=30)
    fetch_retry_count: int = Field(default=3)
    fetch_retry_delay: int = Field(default=2)


class DataSource(DataSourceBase, table=True):
    """共享数据源表，仅供 OCR 读配置"""

    __tablename__ = "bdc_data_source"

    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)
    updated_at: datetime | None = Field(default_factory=get_datetime_utc)


# ===== 枚举定义 =====


class TemplateStatus(str, Enum):
    DRAFT = "draft"  # 草稿
    OFFICIAL = "official"  # 正式发布
    DEPRECATED = "deprecated"  # 已废弃


class VersionChangeType(str, Enum):
    MAJOR = "major"  # 字段增删
    MINOR = "minor"  # 配置调整
    PATCH = "patch"  # 参数微调


class TaskType(str, Enum):
    VALIDATION = "validation"  # 模板验证
    BATCH = "batch"  # 批量任务


class TaskStatus(str, Enum):
    PENDING = "PENDING"  # 待处理
    PROCESSING = "PROCESSING"  # 处理中
    COMPLETED = "COMPLETED"  # 已完成
    FAILED = "FAILED"  # 失败
    PAUSED = "PAUSED"  # 暂停
    CANCELLED = "CANCELLED"  # 已取消


class SubtaskStatus(str, Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class SatisfactionRating(str, Enum):
    SATISFIED = "satisfied"
    NEUTRAL = "neutral"
    UNSATISFIED = "unsatisfied"


class PromptTemplateCategory(str, Enum):
    """提示词模板分类"""
    SYSTEM = "system"  # 系统模板
    USER = "user"  # 用户模板


class ModelProvider(str, Enum):
    """OCR 模型提供者类型"""
    INTERNAL = "internal"  # 院内 OCR 模型 (HTTP 接口)
    OLLAMA = "ollama"  # 本地 Ollama 模型
    CUSTOM = "custom"  # 自定义模型
    PADDLEOCR = "paddleocr"  # PaddleOCR 本地检测+识别
    HTTP = "http"  # PaddleOCR HTTP Server
    ALIYUN = "aliyun"  # 阿里云 OCR
    PPOCRV6 = "ppocrv6"  # PP-OCRv6 Studio 本地模型


# ===== 基础模型 =====


class TimestampMixin(SQLModel):
    """时间戳混入"""

    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        nullable=False,
    )
    updated_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        nullable=False,
    )


class SoftDeleteMixin(SQLModel):
    """软删除混入"""

    is_deleted: bool = Field(default=False, nullable=False)
    deleted_at: datetime | None = Field(default=None, nullable=True)


# ===== 模板相关模型 =====


class OcrTemplateBase(SQLModel):
    """OCR模板基础字段"""

    name: str = Field(max_length=255, nullable=False)
    archive_type: str = Field(max_length=100, nullable=False)  # 档案类型: 买卖合同/产权证等
    archive_id: int | None = Field(default=None)  # 关联的档案ID（上传模式）
    description: str | None = Field(default=None, max_length=500)
    model_name: str = Field(default="qwen2-vl", max_length=100)  # 模型名称
    model_provider: ModelProvider = Field(default=ModelProvider.OLLAMA)  # 模型提供者: internal/ollama/custom
    system_prompt: str | None = Field(default=None)
    user_prompt: str | None = Field(default=None)
    output_schema: dict[str, Any] | None = Field(default=None, sa_type=JSONType)  # JSON Schema
    status: TemplateStatus = Field(default=TemplateStatus.DRAFT)
    division_id: int | None = Field(default=None, index=True)  # 区县ID，用于数据隔离


class OcrTemplate(OcrTemplateBase, TimestampMixin, SoftDeleteMixin, table=True):
    """OCR模板表"""

    __tablename__ = "bdc_ocr_template"

    id: int = Field(default=None, primary_key=True)
    current_version: int = Field(default=1, nullable=False)
    created_by: int | None = Field(default=None, nullable=True)
    versions: list["TemplateVersion"] = Relationship(
        back_populates="template",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )
    validations: list["TemplateValidation"] = Relationship(
        back_populates="template",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class TemplateVersion(TimestampMixin, table=True):
    """模板版本表"""

    __tablename__ = "bdc_template_version"

    id: int = Field(default=None, primary_key=True)
    template_id: int = Field(
        default=None, foreign_key="bdc_ocr_template.id", nullable=False
    )
    version: str = Field(max_length=20, nullable=False)  # e.g. "1.0.0"
    change_type: VersionChangeType = Field(nullable=False)
    change_description: str | None = Field(default=None, max_length=500)
    is_active: bool = Field(default=False, nullable=False)
    system_prompt: str | None = Field(default=None)
    user_prompt: str | None = Field(default=None)
    output_schema: dict[str, Any] | None = Field(default=None, sa_type=JSONType)
    division_id: int = Field(default=0, nullable=False, index=True)

    template: OcrTemplate | None = Relationship(back_populates="versions")
    fields: list["TemplateField"] = Relationship(
        back_populates="version",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class TemplateField(TimestampMixin, table=True):
    """模板字段配置表"""

    __tablename__ = "bdc_template_field"

    id: int = Field(default=None, primary_key=True)
    version_id: int = Field(
        default=None, foreign_key="bdc_template_version.id", nullable=False
    )
    business_field_id: str = Field(max_length=100, nullable=False)  # 业务字段ID
    business_field_name: str = Field(max_length=100, nullable=False)  # 业务字段名称
    field_type: str = Field(max_length=50, nullable=False)  # string/number/date/enum
    field_priority: int = Field(default=1, nullable=False)  # 字段优先级
    archive_type_priority: int = Field(default=1, nullable=False)  # 档案类型优先级
    description: str | None = Field(default=None, max_length=500)
    enum_values: list[str] | None = Field(default=None, sa_type=JSONType)
    division_id: int = Field(default=0, nullable=False, index=True)

    version: TemplateVersion | None = Relationship(back_populates="fields")
    return_fields: list["OcrReturnField"] = Relationship(
        back_populates="template_field",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )
    field_mappings: list["TemplateFieldMapping"] = Relationship(
        back_populates="template_field",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class TemplateFieldMapping(SQLModel, table=True):
    """模板字段映射表 - 配置业务字段到 OCR 提取字段的映射关系和优先级"""

    __tablename__ = "bdc_template_field_mapping"

    id: int = Field(default=None, primary_key=True)
    template_field_id: int = Field(
        default=None, foreign_key="bdc_template_field.id", nullable=False
    )

    # 映射的 OCR 字段
    source_field_key: str = Field(max_length=100, nullable=False)
    priority: int = Field(default=1, nullable=False)

    # 映射类型
    mapping_type: str = Field(default="direct", max_length=20)  # direct/transform/conditional
    transform_rule: dict | None = Field(default=None, sa_type=JSONType)
    division_id: int = Field(default=0, nullable=False, index=True)

    created_at: datetime | None = Field(default_factory=get_datetime_utc)

    template_field: TemplateField | None = Relationship(back_populates="field_mappings")


class OcrReturnField(TimestampMixin, table=True):
    """OCR返回字段表"""

    __tablename__ = "bdc_ocr_return_field"

    id: int = Field(default=None, primary_key=True)
    template_field_id: int = Field(
        default=None, foreign_key="bdc_template_field.id", nullable=False
    )
    label: str = Field(max_length=100, nullable=False)  # 字段标签
    json_key: str = Field(max_length=100, nullable=False)  # JSON key
    priority: int = Field(default=1, nullable=False)  # 优先级
    division_id: int = Field(default=0, nullable=False, index=True)

    template_field: TemplateField | None = Relationship(back_populates="return_fields")


# ===== 任务相关模型 =====


class OcrTaskBase(SQLModel):
    """OCR任务基础字段"""

    task_no: str = Field(default=None, max_length=50)  # 任务编号
    task_type: TaskType
    priority: str = Field(default="NORMAL", max_length=20)  # HIGH/NORMAL/LOW
    template_id: int | None = Field(default=None)
    batch_id: int | None = Field(default=None)  # 批次ID
    description: str | None = Field(default=None, max_length=500)
    division_id: int | None = Field(default=None, index=True)  # 区县ID，用于数据隔离
    concurrency: int = Field(default=5, nullable=False)  # 并发数限制


class OcrTask(OcrTaskBase, TimestampMixin, SoftDeleteMixin, table=True):
    """OCR任务表"""

    __tablename__ = "bdc_ocr_task"

    id: int = Field(default=None, primary_key=True)
    status: TaskStatus = Field(default=TaskStatus.PENDING, nullable=False)
    total_count: int = Field(default=0, nullable=False)  # 子任务总数
    completed_count: int = Field(default=0, nullable=False)  # 已完成数
    failed_count: int = Field(default=0, nullable=False)  # 失败数
    progress: float = Field(default=0.0, nullable=False)  # 进度百分比
    created_by: int | None = Field(default=None, nullable=True)
    started_at: datetime | None = Field(default=None)
    completed_at: datetime | None = Field(default=None)

    subtasks: list["OcrSubtask"] = Relationship(
        back_populates="task",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class OcrSubtask(TimestampMixin, SoftDeleteMixin, table=True):
    """OCR子任务表"""

    __tablename__ = "bdc_ocr_subtask"

    id: int = Field(default=None, primary_key=True)
    task_id: int = Field(
        default=None, foreign_key="bdc_ocr_task.id", nullable=False
    )
    subtask_no: str = Field(default=None, max_length=50)  # 子任务编号
    business_id: str = Field(default=None, max_length=100)  # 业务ID
    archive_id: int | None = Field(default=None)
    archive_type: str = Field(default=None, max_length=50)  # 档案类型
    division_id: int = Field(default=0, nullable=False, index=True)
    template_version_id: int | None = Field(default=None)
    status: SubtaskStatus = Field(default=SubtaskStatus.PENDING, nullable=False)
    retry_count: int = Field(default=0, nullable=False)
    error_message: str | None = Field(default=None, max_length=500)
    queue_name: str | None = Field(default=None, max_length=100)
    message_id: str | None = Field(default=None, max_length=100)  # MQ message ID
    processing_time_ms: int | None = Field(default=None)
    started_at: datetime | None = Field(default=None)
    completed_at: datetime | None = Field(default=None)
    legacy_task_status: int | None = Field(default=None)
    file_id: int | None = Field(default=None)
    file_pageno: int = Field(default=1)
    file_name: str | None = Field(default=None, max_length=500)
    file_type: int | None = Field(default=None)
    file_pagecount: int | None = Field(default=None)
    ocr_image_type: str | None = Field(default=None, max_length=100)
    cred_id: int | None = Field(default=None)
    cred_name: str | None = Field(default=None, max_length=200)
    datasource: str | None = Field(default=None, max_length=50)
    main_type_name: str | None = Field(default=None, max_length=500)
    subtype_id: int | None = Field(default=None)
    subtype_name: str | None = Field(default=None, max_length=200)
    is_valid: bool = Field(default=True)
    dyid: str | None = Field(default=None, max_length=100)
    imgno: str | None = Field(default=None, max_length=200)
    img_uuids: str | None = Field(default=None)
    batch_no: str | None = Field(default=None, max_length=100)
    img_batch: int = Field(default=1)

    task: OcrTask | None = Relationship(back_populates="subtasks")
    results: list["OcrResult"] = Relationship(
        back_populates="subtask",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class OcrResult(TimestampMixin, table=True):
    """OCR识别原始结果表"""

    __tablename__ = "bdc_ocr_result"

    id: int = Field(default=None, primary_key=True)
    subtask_id: int = Field(
        default=None, foreign_key="bdc_ocr_subtask.id", nullable=False
    )

    # 档案信息
    business_id: str = Field(max_length=100, nullable=False)
    business_type: str = Field(max_length=50, nullable=False)
    division_id: int = Field(nullable=False)
    archive_id: int | None = Field(default=None)
    archive_type: str = Field(max_length=50, nullable=False)
    archive_file_uuids: dict | None = Field(default=None, sa_type=JSONType)  # JSONB
    archive_code: str | None = Field(max_length=100, default=None)
    ocr_template_id: int | None = Field(default=None)

    # OCR 原始结果
    ocr_result_json: dict[str, Any] = Field(sa_type=JSONType, nullable=False)
    bizid: str | None = Field(default=None, max_length=100)
    dyid: str | None = Field(default=None, max_length=100)
    img_type: str | None = Field(default=None, max_length=50)
    imgno: str | None = Field(default=None, max_length=100)
    datasource: str | None = Field(default=None, max_length=50)
    img_urls: str | None = Field(default=None)
    img_urls_n: str | None = Field(default=None)
    batch_no: str | None = Field(default=None, max_length=100)
    is_processed: int = Field(default=0)
    img_ids: str | None = Field(default=None)
    img_uuids: str | None = Field(default=None)
    img_batch: int = Field(default=1)

    # 解析状态
    parse_status: str = Field(default="pending", max_length=20)  # pending/processing/completed/failed
    parse_error: str | None = Field(default=None)
    lookup_status: str = Field(default="pending", max_length=20)
    lookup_error: str | None = Field(default=None)
    lookup_started_at: datetime | None = Field(default=None)
    lookup_completed_at: datetime | None = Field(default=None)

    # 整体审核状态
    audit_status: str = Field(default="pending", max_length=20)  # pending/auto_approved/approved/rejected
    audit_type: str = Field(default="auto", max_length=20)  # auto/manual
    audit_rule: str | None = Field(max_length=100)
    audited_by: int | None = Field(default=None)
    audited_at: datetime | None = Field(default=None)
    audit_comment: str | None = Field(default=None)

    # 同步状态
    is_synced: bool = Field(default=False)
    synced_at: datetime | None = Field(default=None)
    sync_fail_reason: str | None = Field(default=None)

    subtask: OcrSubtask | None = Relationship(back_populates="results")
    fields: list["OcrResultField"] = Relationship(
        back_populates="ocr_result",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )
    unions: list["OcrResultUnion"] = Relationship(
        back_populates="ocr_result",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class OcrResultField(SQLModel, table=True):
    """OCR结果字段表 - 存储解析后的结构化字段，支持 SCALAR/OBJECT/TABLE 三种类型"""

    __tablename__ = "bdc_ocr_result_fields"

    id: int = Field(default=None, primary_key=True)
    ocr_result_id: int = Field(
        default=None, foreign_key="bdc_ocr_result.id", nullable=False
    )

    # 字段标识
    field_key: str = Field(max_length=100, nullable=False)
    field_category: str = Field(default="SCALAR", max_length=20)  # SCALAR/OBJECT/TABLE
    field_path: str | None = Field(default=None, max_length=255)
    source_name: str | None = Field(default=None, max_length=100)
    field_order: int = Field(default=0)
    field_type: str = Field(default="scalar", max_length=20)  # scalar/object/array_item
    # 字段类型分类（来自 bdc_ocr_v1.7）：1=房屋信息, 2=权利人信息, 3=权证及业务信息
    field_type_class: int | None = Field(default=None, nullable=True)
    # 选择状态：0=未选, 1=最优, 2=同档案类型重复项
    is_select: int = Field(default=0, nullable=False)
    division_id: int = Field(default=0, nullable=False, index=True)

    # 字段值
    field_value: str | None = Field(default=None)
    field_confidence: float | None = Field(default=None)
    field_bbox: list[float] | None = Field(default=None, sa_type=JSONType)
    field_page: int | None = Field(default=None)
    business_id: str | None = Field(default=None, max_length=100)
    bizid: str | None = Field(default=None, max_length=100)
    img_type: str | None = Field(default=None, max_length=50)
    img_type_name: str | None = Field(default=None, max_length=100)
    imgno: str | None = Field(default=None, max_length=100)
    dyid: str | None = Field(default=None, max_length=100)
    img_batch: int = Field(default=1)
    img_order: int = Field(default=1)
    img_uuids: str | None = Field(default=None)
    img_file_name: str | None = Field(default=None, max_length=1000)
    img_width: int = Field(default=0)
    img_height: int = Field(default=0)
    bbox_x1: int = Field(default=0)
    bbox_y1: int = Field(default=0)
    bbox_x2: int = Field(default=0)
    bbox_y2: int = Field(default=0)
    page: int = Field(default=1)
    field_type_name: str | None = Field(default=None, max_length=50)
    ori_field_value: str | None = Field(default=None)
    check_status: int = Field(default=0)
    check_remark: str | None = Field(default=None)
    sync_status: int = Field(default=0)
    is_processed: int = Field(default=0)
    is_same: int = Field(default=0)
    field_value_result: str | None = Field(default=None)  # 标准化后的字段值（来自 bdc_ocr_v1.7）
    datasource: str | None = Field(default=None, max_length=50)
    batch_no: str | None = Field(default=None, max_length=100)

    # 层级定位（OBJECT/TABLE 类型）
    parent_key: str | None = Field(max_length=100)
    line_index: int = Field(default=0)

    # 字段级审核状态（兼容旧 audit 字段，同时新增 review 字段）
    audit_status: str = Field(default="pending", max_length=20)
    audit_decision: str | None = Field(max_length=20)
    field_corrected_value: str | None = Field(default=None)
    audited_by: int | None = Field(default=None)
    audited_at: datetime | None = Field(default=None)
    audit_comment: str | None = Field(default=None)
    review_status: str = Field(default="pending", max_length=20)
    review_result: str | None = Field(default=None, max_length=20)
    issue_category: str | None = Field(default=None, max_length=50)
    issue_subcategory: str | None = Field(default=None, max_length=100)
    review_note: str | None = Field(default=None)
    reviewed_by: int | None = Field(default=None)
    reviewed_at: datetime | None = Field(default=None)

    created_at: datetime | None = Field(default_factory=get_datetime_utc)

    ocr_result: OcrResult | None = Relationship(back_populates="fields")


class OcrResultUnion(SQLModel, table=True):
    """OCR结果合并表 - 存储优先级合并后的最终业务字段结果"""

    __tablename__ = "bdc_ocr_result_union"

    id: int = Field(default=None, primary_key=True)
    ocr_result_id: int = Field(
        default=None, foreign_key="bdc_ocr_result.id", nullable=False
    )

    # 档案信息（冗余存储，便于查询）
    business_id: str = Field(max_length=100, nullable=False)
    business_type: str | None = Field(max_length=50)
    division_id: int = Field(nullable=False)
    archive_id: int | None = Field(default=None)
    archive_type: str | None = Field(max_length=50)
    ocr_template_id: int | None = Field(default=None)

    # 业务字段标识
    business_field_id: str = Field(max_length=100, nullable=False)
    business_field_name: str = Field(max_length=100, nullable=False)

    # 最终值
    field_value: str | None = Field(default=None)
    field_confidence: float | None = Field(default=None)
    source_field_key: str | None = Field(max_length=100)
    source_values: dict | None = Field(default=None, sa_type=JSONType)  # 所有候选值
    ori_field_value: str | None = Field(default=None)
    is_same: int = Field(default=0)
    sync_status: int = Field(default=0)
    sync_fail_reason: str | None = Field(default=None)
    selected_field_id: int | None = Field(default=None)
    img_type: str | None = Field(default=None, max_length=50)
    imgno: str | None = Field(default=None, max_length=100)
    dyid: str | None = Field(default=None, max_length=100)

    # 审核状态
    audit_status: str = Field(default="pending", max_length=20)
    audited_by: int | None = Field(default=None)
    audited_at: datetime | None = Field(default=None)
    field_corrected_value: str | None = Field(default=None)
    audit_comment: str | None = Field(default=None)
    review_status: str = Field(default="pending", max_length=20)
    review_result: str | None = Field(default=None, max_length=20)
    issue_category: str | None = Field(default=None, max_length=50)
    issue_subcategory: str | None = Field(default=None, max_length=100)
    review_note: str | None = Field(default=None)
    reviewed_by: int | None = Field(default=None)
    reviewed_at: datetime | None = Field(default=None)

    created_at: datetime | None = Field(default_factory=get_datetime_utc)

    ocr_result: OcrResult | None = Relationship(back_populates="unions")


class OcrLookupRule(TimestampMixin, SoftDeleteMixin, table=True):
    """OCR 标准值回查规则表"""

    __tablename__ = "bdc_ocr_lookup_rule"

    id: int = Field(default=None, primary_key=True)
    name: str = Field(max_length=100, nullable=False)
    field_scope: str = Field(max_length=20, nullable=False)  # field/union
    field_key: str | None = Field(default=None, max_length=100)
    business_field_id: str | None = Field(default=None, max_length=100)
    archive_type: str | None = Field(default=None, max_length=50)
    division_id: int | None = Field(default=None, index=True)
    data_source_id: int = Field(default=None, foreign_key="bdc_data_source.id", nullable=False)
    lookup_table: str = Field(max_length=255, nullable=False)
    lookup_field: str = Field(max_length=100, nullable=False)
    lookup_key_column: str = Field(max_length=100, nullable=False)
    lookup_key_source: str = Field(max_length=50, nullable=False)
    key_type: str = Field(default="string", max_length=20)
    compare_type: str = Field(default="exact", max_length=20)
    compare_config: dict[str, Any] | None = Field(default=None, sa_type=JSONType)
    priority: int = Field(default=1, nullable=False)
    is_active: bool = Field(default=True, nullable=False)


class TemplateValidation(TimestampMixin, SoftDeleteMixin, table=True):
    """模板验证记录表"""

    __tablename__ = "bdc_template_validation"

    id: int = Field(default=None, primary_key=True)
    template_id: int = Field(
        default=None, foreign_key="bdc_ocr_template.id", nullable=False
    )
    # 注意：不使用外键约束，因为 archive_id 在 archive-api 中是 integer 类型
    archive_id: int | None = Field(default=None)
    task_id: int | None = Field(default=None, nullable=True)
    status: str = Field(default="pending", max_length=20)  # pending/processing/success/failed
    progress: float = Field(default=0.0)
    ocr_result_json: dict[str, Any] | None = Field(default=None, sa_type=JSONType)
    satisfaction_rating: SatisfactionRating | None = Field(default=None)
    satisfaction_feedback: str | None = Field(default=None, max_length=1000)
    validated_by: int | None = Field(default=None, nullable=True)
    division_id: int | None = Field(default=None, index=True)  # 区县ID，用于数据隔离

    template: OcrTemplate | None = Relationship(back_populates="validations")


class FieldConflict(TimestampMixin, table=True):
    """字段冲突记录表"""

    __tablename__ = "bdc_field_conflict"

    id: int = Field(default=None, primary_key=True)
    business_id: str = Field(max_length=100, nullable=False)
    division_id: int = Field(nullable=False)
    field_name: str = Field(max_length=100, nullable=False)
    conflict_values: list[dict[str, Any]] = Field(default=None, sa_type=JSONType)
    selected_value: str | None = Field(default=None)
    selected_source: str | None = Field(default=None, max_length=100)
    select_reason: str | None = Field(default=None, max_length=50)
    manual_override: bool = Field(default=False)
    override_user_id: int | None = Field(default=None)
    audit_log: dict[str, Any] | None = Field(default=None, sa_type=JSONType)


class AlertRule(TimestampMixin, SoftDeleteMixin, table=True):
    """预警规则配置表"""

    __tablename__ = "bdc_alert_rule"

    id: int = Field(default=None, primary_key=True)
    rule_name: str = Field(max_length=100, nullable=False, description="规则名称")
    alert_type: str = Field(max_length=50, nullable=False, description="预警类型: SUCCESS_RATE/QUEUE_BACKLOG/PROCESSING_TIME")
    threshold_value: float = Field(nullable=False, description="阈值")
    threshold_period_minutes: int = Field(default=5, description="统计周期(分钟)")
    enabled: bool = Field(default=True, nullable=False)
    division_id: int | None = Field(default=None, index=True, description="区县ID，NULL表示全局")
    notify_emails: str | None = Field(default=None, max_length=500, description="通知邮箱列表，逗号分隔")
    description: str | None = Field(default=None, max_length=500, description="规则描述")


class AlertRecord(TimestampMixin, table=True):
    """预警记录表"""

    __tablename__ = "bdc_alert_record"

    id: int = Field(default=None, primary_key=True)
    rule_id: int | None = Field(default=None, foreign_key="bdc_alert_rule.id")
    alert_type: str = Field(max_length=50, nullable=False, description="预警类型")
    trigger_value: float = Field(nullable=False, description="触发时的实际值")
    threshold_value: float = Field(nullable=False, description="阈值")
    message: str = Field(max_length=500, nullable=False, description="预警消息")
    is_resolved: bool = Field(default=False, nullable=False)
    resolved_at: datetime | None = Field(default=None)
    resolved_by: int | None = Field(default=None, description="解决人")
    division_id: int | None = Field(default=None, index=True, description="区县ID")


class PromptTemplate(TimestampMixin, table=True):
    """提示词模板表"""

    __tablename__ = "bdc_prompt_template"

    id: int = Field(default=None, primary_key=True)
    name: str = Field(max_length=100, nullable=False)
    description: str | None = Field(default=None, max_length=500)
    system_prompt: str = Field(nullable=False)
    user_prompt: str | None = Field(default=None)
    category: PromptTemplateCategory = Field(default=PromptTemplateCategory.USER)
    is_default: bool = Field(default=False)
    is_active: bool = Field(default=True, nullable=False)
    is_deleted: bool = Field(default=False, nullable=False)
    deleted_at: datetime | None = Field(default=None, nullable=True)
    division_id: int | None = Field(default=None, index=True)
    created_by: int | None = Field(default=None)


class TemplateHistoryAction(str, Enum):
    """模板历史操作类型"""
    CREATE = "create"
    UPDATE = "update"
    PUBLISH = "publish"
    ROLLBACK = "rollback"
    DELETE = "delete"


class OcrTemplateHistory(TimestampMixin, table=True):
    """模板变更历史记录表"""

    __tablename__ = "bdc_template_history"

    id: int = Field(default=None, primary_key=True)
    template_id: int = Field(
        default=None, foreign_key="bdc_ocr_template.id", nullable=False
    )
    action: TemplateHistoryAction = Field(nullable=False)
    operator_id: int | None = Field(default=None, description="操作用户ID")
    detail: str | None = Field(default=None, max_length=1000, description="变更详情 JSON")
    version: str | None = Field(default=None, max_length=20, description="关联版本号")
    division_id: int = Field(default=0, nullable=False, index=True)
