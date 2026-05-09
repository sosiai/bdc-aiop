"""
系统配置模块 - 数据模型

参考文档: docs/04-data-model/data-governance-tables.md
对应表:
- bdc_business_field (业务字段表)
- bdc_archive_type (档案类型表)
- bdc_data_source (数据源配置表)
- bdc_data_source_sql (SQL模板表)
- bdc_prompt_template (提示词模板表)
- bdc_ocr_model (OCR模型配置表)
- bdc_interface_config (接口配置表)
- bdc_system_param (系统参数表)
- bdc_audit_log (操作日志表)
"""

import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import JSON as SA_JSON
from sqlmodel import Field, SQLModel


def get_datetime_utc() -> datetime:
    """获取当前 UTC 时间"""
    return datetime.now(timezone.utc)


# ============================================================================
# 业务字段表 (bdc_business_field)
# ============================================================================

class BusinessFieldBase(SQLModel):
    """业务字段基础属性"""
    field_code: str = Field(max_length=50, description="字段编码，唯一标识")
    field_name: str = Field(max_length=100, description="字段名称，如 登记时间")
    field_type: str = Field(max_length=20, description="字段类型：text/number/date/enum/boolean")
    field_category: Optional[str] = Field(default=None, max_length=50, description="字段分类")
    description: Optional[str] = Field(default=None, description="字段描述")
    validation_rule: Optional[str] = Field(default=None, max_length=500, description="验证规则正则")
    example_value: Optional[str] = Field(default=None, max_length=200, description="示例值")
    is_enum: bool = Field(default=False, description="是否枚举类型")
    enum_values: Optional[dict[str, Any]] = Field(default=None, sa_type=SA_JSON, description="枚举值列表")
    enum_description: Optional[str] = Field(default=None, description="枚举值说明")
    is_public: bool = Field(default=True, description="是否全局共享")
    division_id: Optional[int] = Field(default=None, description="所属区县（私有字段）")
    is_active: bool = Field(default=True, description="是否启用")
    sort_order: int = Field(default=0, description="排序号")


class BusinessFieldCreate(BusinessFieldBase):
    """业务字段创建 Schema"""
    pass


class BusinessFieldUpdate(SQLModel):
    """业务字段更新 Schema"""
    field_code: Optional[str] = None
    field_name: Optional[str] = None
    field_type: Optional[str] = None
    field_category: Optional[str] = None
    description: Optional[str] = None
    validation_rule: Optional[str] = None
    example_value: Optional[str] = None
    is_enum: Optional[bool] = None
    enum_values: Optional[dict[str, Any]] = None
    enum_description: Optional[str] = None
    is_public: Optional[bool] = None
    division_id: Optional[int] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None


class BusinessField(BusinessFieldBase, table=True):
    """
    业务字段表 (bdc_business_field)

    索引: PRIMARY KEY (id), UNIQUE (field_code), INDEX (division_id)
    """
    __tablename__ = "bdc_business_field"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_by: Optional[int] = Field(default=None, description="创建人")
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="更新时间"
    )


class BusinessFieldPublic(BusinessFieldBase):
    """业务字段公开信息"""
    id: int
    created_by: Optional[int] = None
    created_at: Optional[datetime] = None


# ============================================================================
# 档案类型表 (bdc_archive_type)
# ============================================================================

class ArchiveTypeBase(SQLModel):
    """档案类型基础属性"""
    type_code: str = Field(max_length=50, description="类型编码")
    type_name: str = Field(max_length=100, description="类型名称")
    category: Optional[str] = Field(default=None, max_length=50, description="分类")
    parent_code: Optional[str] = Field(default=None, max_length=50, description="父级类型编码")
    match_keywords: Optional[dict[str, Any]] = Field(default=None, sa_type=SA_JSON, description="匹配关键字，格式: {keyword: index}")
    exclude_keywords: Optional[dict[str, Any]] = Field(default=None, sa_type=SA_JSON, description="排除关键字，格式: {keyword: index}")
    match_logic: str = Field(default="fuzzy", max_length=20, description="匹配逻辑：fuzzy/exact")
    priority: int = Field(default=0, description="档案类型优先级")
    sort_order: int = Field(default=0, description="排序号")
    is_public: bool = Field(default=True, description="是否全局共享")
    division_id: Optional[int] = Field(default=None, description="所属区县")
    is_active: bool = Field(default=True, description="是否启用")


class ArchiveTypeCreate(ArchiveTypeBase):
    """档案类型创建 Schema"""
    pass


class ArchiveTypeUpdate(SQLModel):
    """档案类型更新 Schema"""
    type_code: Optional[str] = None
    type_name: Optional[str] = None
    category: Optional[str] = None
    parent_code: Optional[str] = None
    match_keywords: Optional[dict[str, Any]] = None
    exclude_keywords: Optional[dict[str, Any]] = None
    match_logic: Optional[str] = None
    priority: Optional[int] = None
    sort_order: Optional[int] = None
    is_public: Optional[bool] = None
    division_id: Optional[int] = None
    is_active: Optional[bool] = None


class ArchiveType(ArchiveTypeBase, table=True):
    """
    档案类型表 (bdc_archive_type)

    索引: PRIMARY KEY (id), UNIQUE (type_code), INDEX (type_code), INDEX (division_id)
    """
    __tablename__ = "bdc_archive_type"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_by: Optional[int] = Field(default=None, description="创建人")
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="更新时间"
    )


class ArchiveTypePublic(ArchiveTypeBase):
    """档案类型公开信息"""
    id: int
    created_by: Optional[int] = None
    created_at: Optional[datetime] = None


# ============================================================================
# 数据源配置表 (bdc_data_source)
# ============================================================================

class DataSourceBase(SQLModel):
    """数据源基础属性"""
    name: str = Field(max_length=100, description="数据源名称")
    division_id: Optional[int] = Field(default=None, description="所属区县")
    is_public: bool = Field(default=False, description="是否全局共享")
    db_type: str = Field(max_length=20, description="数据库类型")
    host: str = Field(max_length=255, description="主机地址")
    port: int = Field(description="端口")
    database_name: str = Field(max_length=100, description="数据库名")
    username: str = Field(max_length=100, description="连接用户名")
    password_enc: str = Field(max_length=500, description="加密后的密码")
    connection_url: Optional[str] = Field(default=None, max_length=500, description="完整连接URL")
    schema_name: Optional[str] = Field(default=None, max_length=100, description="Schema名称")
    is_active: bool = Field(default=True, description="是否启用")
    last_test_at: Optional[datetime] = Field(default=None, description="最后测试时间")
    last_test_status: Optional[str] = Field(default=None, max_length=20, description="最后测试状态")
    # 图片获取接口配置
    fetch_url: Optional[str] = Field(default=None, max_length=500, description="图片获取接口URL")
    fetch_headers: Optional[dict[str, Any]] = Field(default=None, sa_type=SA_JSON, description="请求头")
    fetch_cookies: Optional[str] = Field(default=None, max_length=1000, description="Cookies")
    fetch_timeout: int = Field(default=30, description="超时时间(秒)")
    fetch_retry_count: int = Field(default=3, description="重试次数")
    fetch_retry_delay: int = Field(default=2, description="重试间隔(秒)")


class DataSourceCreate(DataSourceBase):
    """数据源创建 Schema"""
    pass


class DataSourceUpdate(SQLModel):
    """数据源更新 Schema"""
    name: Optional[str] = None
    division_id: Optional[int] = None
    is_public: Optional[bool] = None
    db_type: Optional[str] = None
    host: Optional[str] = None
    port: Optional[int] = None
    database_name: Optional[str] = None
    username: Optional[str] = None
    password_enc: Optional[str] = None
    connection_url: Optional[str] = None
    schema_name: Optional[str] = None
    is_active: Optional[bool] = None
    last_test_at: Optional[datetime] = None
    last_test_status: Optional[str] = None
    fetch_url: Optional[str] = None
    fetch_headers: Optional[dict[str, Any]] = None
    fetch_cookies: Optional[str] = None
    fetch_timeout: Optional[int] = None
    fetch_retry_count: Optional[int] = None
    fetch_retry_delay: Optional[int] = None


class DataSource(DataSourceBase, table=True):
    """
    数据源配置表 (bdc_data_source)

    索引: PRIMARY KEY (id), INDEX (division_id), INDEX (is_public)
    """
    __tablename__ = "bdc_data_source"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_by: Optional[int] = Field(default=None, description="创建人")
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="更新时间"
    )


class DataSourcePublic(DataSourceBase):
    """数据源公开信息"""
    id: int
    created_by: Optional[int] = None
    created_at: Optional[datetime] = None


# ============================================================================
# 数据源 SQL 模板表 (bdc_data_source_sql)
# ============================================================================

class DataSourceSqlBase(SQLModel):
    """SQL模板基础属性"""
    division_id: int = Field(default=0, description="所属区县")
    data_source_id: int = Field(description="数据源ID")
    source_type: str = Field(max_length=20, description="数据来源类型：1100/2020/1910")
    archive_type: str = Field(max_length=50, description="档案类型编码")
    sql_template: str = Field(description="SQL模板")
    params_schema: Optional[dict[str, Any]] = Field(default=None, sa_type=SA_JSON, description="参数Schema定义")
    result_schema: Optional[dict[str, Any]] = Field(default=None, sa_type=SA_JSON, description="结果Schema定义")
    description: Optional[str] = Field(default=None, description="描述")
    is_active: bool = Field(default=True, description="是否启用")


class DataSourceSqlCreate(DataSourceSqlBase):
    """SQL模板创建 Schema"""
    pass


class DataSourceSqlUpdate(SQLModel):
    """SQL模板更新 Schema"""
    data_source_id: Optional[int] = None
    source_type: Optional[str] = None
    archive_type: Optional[str] = None
    sql_template: Optional[str] = None
    params_schema: Optional[dict[str, Any]] = None
    result_schema: Optional[dict[str, Any]] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class DataSourceSql(DataSourceSqlBase, table=True):
    """
    数据源 SQL 模板表 (bdc_data_source_sql)

    索引: PRIMARY KEY (id), INDEX (data_source_id), INDEX (source_type, archive_type)
    """
    __tablename__ = "bdc_data_source_sql"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="更新时间"
    )


class DataSourceSqlPublic(DataSourceSqlBase):
    """SQL模板公开信息"""
    id: int
    created_at: Optional[datetime] = None


# ============================================================================
# 提示词模板表 (bdc_prompt_template)
# ============================================================================

class PromptTemplateBase(SQLModel):
    """提示词模板基础属性"""
    template_name: str = Field(max_length=100, description="模板名称")
    template_type: str = Field(max_length=20, description="模板类型：system/user")
    content: str = Field(description="提示词内容")
    archive_type: Optional[str] = Field(default=None, max_length=50, description="关联档案类型")
    is_public: bool = Field(default=True, description="是否全局共享")
    division_id: Optional[int] = Field(default=None, description="所属区县")
    is_active: bool = Field(default=True, description="是否启用")


class PromptTemplateCreate(PromptTemplateBase):
    """提示词模板创建 Schema"""
    pass


class PromptTemplateUpdate(SQLModel):
    """提示词模板更新 Schema"""
    template_name: Optional[str] = None
    template_type: Optional[str] = None
    content: Optional[str] = None
    archive_type: Optional[str] = None
    is_public: Optional[bool] = None
    division_id: Optional[int] = None
    is_active: Optional[bool] = None


class PromptTemplate(PromptTemplateBase, table=True):
    """
    提示词模板表 (bdc_prompt_template)

    索引: PRIMARY KEY (id), INDEX (template_type), INDEX (archive_type)
    """
    __tablename__ = "bdc_prompt_template"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_by: Optional[int] = Field(default=None, description="创建人")
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="更新时间"
    )


class PromptTemplatePublic(PromptTemplateBase):
    """提示词模板公开信息"""
    id: int
    created_by: Optional[int] = None
    created_at: Optional[datetime] = None


# ============================================================================
# OCR 模型配置表 (bdc_ocr_model)
# ============================================================================

class OcrModelBase(SQLModel):
    """OCR模型基础属性"""
    division_id: int = Field(default=0, description="所属区县")
    model_name: str = Field(max_length=100, description="模型名称")
    provider: str = Field(max_length=20, description="提供方：internal/ollama/custom")
    endpoint_url: Optional[str] = Field(default=None, max_length=500, description="API端点URL")
    request_headers: Optional[dict[str, Any]] = Field(default=None, sa_type=SA_JSON, description="请求头配置")
    auth_type: Optional[str] = Field(default=None, max_length=20, description="认证类型")
    auth_config: Optional[dict[str, Any]] = Field(default=None, sa_type=SA_JSON, description="认证配置")
    timeout_seconds: int = Field(default=30, description="超时秒数")
    is_active: bool = Field(default=True, description="是否启用")


class OcrModelCreate(OcrModelBase):
    """OCR模型创建 Schema"""
    pass


class OcrModelUpdate(SQLModel):
    """OCR模型更新 Schema"""
    model_name: Optional[str] = None
    provider: Optional[str] = None
    endpoint_url: Optional[str] = None
    request_headers: Optional[dict[str, Any]] = None
    auth_type: Optional[str] = None
    auth_config: Optional[dict[str, Any]] = None
    timeout_seconds: Optional[int] = None
    is_active: Optional[bool] = None


class OcrModel(OcrModelBase, table=True):
    """
    OCR 模型配置表 (bdc_ocr_model)

    索引: PRIMARY KEY (id), INDEX (provider)
    """
    __tablename__ = "bdc_ocr_model"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="更新时间"
    )


class OcrModelPublic(OcrModelBase):
    """OCR模型公开信息"""
    id: int
    created_at: Optional[datetime] = None


# ============================================================================
# 接口配置表 (bdc_interface_config)
# ============================================================================

class InterfaceConfigBase(SQLModel):
    """接口配置基础属性"""
    interface_code: str = Field(max_length=50, description="接口编码")
    interface_name: str = Field(max_length=100, description="接口名称")
    interface_type: str = Field(max_length=20, description="接口类型：ocr/archive/storage")
    endpoint_url: str = Field(max_length=500, description="接口地址")
    request_method: str = Field(default="POST", max_length=10, description="请求方法")
    request_headers: Optional[dict[str, Any]] = Field(default=None, sa_type=SA_JSON, description="请求头")
    auth_type: Optional[str] = Field(default=None, max_length=20, description="认证类型")
    auth_config: Optional[dict[str, Any]] = Field(default=None, sa_type=SA_JSON, description="认证配置")
    timeout_seconds: int = Field(default=30, description="超时秒数")
    retry_count: int = Field(default=3, description="重试次数")
    is_active: bool = Field(default=True, description="是否启用")


class InterfaceConfigCreate(InterfaceConfigBase):
    """接口配置创建 Schema"""
    pass


class InterfaceConfigUpdate(SQLModel):
    """接口配置更新 Schema"""
    interface_code: Optional[str] = None
    interface_name: Optional[str] = None
    interface_type: Optional[str] = None
    endpoint_url: Optional[str] = None
    request_method: Optional[str] = None
    request_headers: Optional[dict[str, Any]] = None
    auth_type: Optional[str] = None
    auth_config: Optional[dict[str, Any]] = None
    timeout_seconds: Optional[int] = None
    retry_count: Optional[int] = None
    is_active: Optional[bool] = None


class InterfaceConfig(InterfaceConfigBase, table=True):
    """
    接口配置表 (bdc_interface_config)

    索引: PRIMARY KEY (id), UNIQUE (interface_code), INDEX (interface_code), INDEX (interface_type)
    """
    __tablename__ = "bdc_interface_config"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="更新时间"
    )


class InterfaceConfigPublic(InterfaceConfigBase):
    """接口配置公开信息"""
    id: int
    created_at: Optional[datetime] = None


# ============================================================================
# 系统参数表 (bdc_system_param)
# ============================================================================

class SystemParamBase(SQLModel):
    """系统参数基础属性"""
    param_key: str = Field(max_length=100, description="参数键")
    param_value: str = Field(description="参数值")
    param_type: str = Field(default="STRING", max_length=20, description="参数类型")
    description: Optional[str] = Field(default=None, description="参数描述")
    division_id: Optional[int] = Field(default=None, description="所属区县")
    is_public: bool = Field(default=True, description="是否全局共享")


class SystemParamCreate(SystemParamBase):
    """系统参数创建 Schema"""
    pass


class SystemParamUpdate(SQLModel):
    """系统参数更新 Schema"""
    param_key: Optional[str] = None
    param_value: Optional[str] = None
    param_type: Optional[str] = None
    description: Optional[str] = None
    division_id: Optional[int] = None
    is_public: Optional[bool] = None


class SystemParam(SystemParamBase, table=True):
    """
    系统参数表 (bdc_system_param)

    索引: PRIMARY KEY (id), UNIQUE (param_key), INDEX (param_key)
    """
    __tablename__ = "bdc_system_param"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="更新时间"
    )


class SystemParamPublic(SystemParamBase):
    """系统参数公开信息"""
    id: int
    created_at: Optional[datetime] = None


# ============================================================================
# 操作日志表 (bdc_audit_log)
# ============================================================================

class AuditLogBase(SQLModel):
    """操作日志基础属性"""
    user_id: Optional[int] = Field(default=None, description="操作用户")
    division_id: Optional[int] = Field(default=None, description="操作区县")
    operation: str = Field(max_length=50, description="操作类型")
    resource_type: str = Field(max_length=50, description="资源类型")
    resource_id: Optional[int] = Field(default=None, description="资源ID")
    request_url: Optional[str] = Field(default=None, max_length=500, description="请求URL")
    request_method: Optional[str] = Field(default=None, max_length=10, description="请求方法")
    request_params: Optional[dict[str, Any]] = Field(default=None, sa_type=SA_JSON, description="请求参数")
    response_status: Optional[int] = Field(default=None, description="响应状态码")
    error_message: Optional[str] = Field(default=None, description="错误信息")
    ip_address: Optional[str] = Field(default=None, max_length=45, description="IP地址")
    user_agent: Optional[str] = Field(default=None, max_length=500, description="User-Agent")
    duration_ms: Optional[int] = Field(default=None, description="执行耗时")


class AuditLogCreate(AuditLogBase):
    """操作日志创建 Schema"""
    pass


class AuditLog(AuditLogBase, table=True):
    """
    操作日志表 (bdc_audit_log)

    索引: PRIMARY KEY (id), INDEX (user_id), INDEX (division_id), INDEX (operation)
    """
    __tablename__ = "bdc_audit_log"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )


class AuditLogPublic(AuditLogBase):
    """操作日志公开信息"""
    id: int
    created_at: Optional[datetime] = None
