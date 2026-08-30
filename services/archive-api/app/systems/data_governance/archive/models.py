"""
档案管理模块 - 数据模型

参考文档: docs/04-data-model/data-governance-tables.md
对应表:
- bdc_archive_batch (档案批次表)
- bdc_archive (档案表)
- bdc_archive_file (档案文件表)
- bdc_business_source (业务来源表)
- bdc_archive_type (档案类型表, 只读)
"""

from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import JSON, Index
from sqlmodel import Field, SQLModel


def get_datetime_utc() -> datetime:
    """获取当前 UTC 时间"""
    return datetime.now(timezone.utc)


# ============================================================================
# 档案批次表 (bdc_archive_batch)
# ============================================================================

class ArchiveBatchStatus(str):
    """批次状态"""
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class ArchiveBatchBase(SQLModel):
    """批次基础属性"""
    batch_no: str = Field(max_length=50, description="批次编号")
    batch_name: str = Field(max_length=200, description="批次名称")
    division_id: int = Field(description="所属区县")
    data_source_id: Optional[int] = Field(default=None, description="数据源ID")
    data_source_sql_id: Optional[int] = Field(default=None, description="SQL模板ID")
    source_type: str = Field(max_length=20, description="数据来源：1100/2020/1910")
    archive_type: Optional[str] = Field(default=None, max_length=50, description="档案类型编码")
    archive_type_name: Optional[str] = Field(default=None, max_length=100, description="档案类型名称")
    query_conditions: Optional[dict[str, Any]] = Field(default=None, sa_type=JSON, description="查询条件")
    total_count: int = Field(default=0, description="档案总数")
    status: str = Field(default=ArchiveBatchStatus.PENDING, description="状态")


class ArchiveBatchCreate(ArchiveBatchBase):
    """批次创建 Schema"""
    created_by: Optional[int] = Field(default=None, description="创建人")


class ArchiveBatchUpdate(SQLModel):
    """批次更新 Schema"""
    batch_name: Optional[str] = None
    total_count: Optional[int] = None
    status: Optional[str] = None
    query_conditions: Optional[dict[str, Any]] = None


class ArchiveBatch(ArchiveBatchBase, table=True):
    """
    档案批次表 (bdc_archive_batch)

    索引: PRIMARY KEY (id), UNIQUE (batch_no), INDEX (division_id), INDEX (status)
    """
    __tablename__ = "bdc_archive_batch"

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
    is_deleted: bool = Field(default=False, index=True, description="是否删除")
    deleted_at: Optional[datetime] = Field(default=None, description="删除时间")
    # 统计字段
    processed_count: int = Field(default=0, description="已处理文件数")
    success_count: int = Field(default=0, description="成功数")
    failed_count: int = Field(default=0, description="失败数")
    no_file_count: int = Field(default=0, description="无档案文件数")
    last_progress_at: Optional[datetime] = Field(default=None, description="最后更新时间")


# ============================================================================
# 档案表 (bdc_archive)
# ============================================================================

class ArchiveFileStatus(str):
    """文件状态"""
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class ArchiveBase(SQLModel):
    """档案基础属性"""
    business_id: str = Field(max_length=100, description="业务号")
    business_type: str = Field(max_length=50, description="业务类型")
    division_id: int = Field(description="所属区县")
    archive_type: str = Field(max_length=50, description="档案类型编码")
    archive_type_name: Optional[str] = Field(default=None, max_length=100, description="档案类型名称")
    batch_id: Optional[int] = Field(default=None, description="所属批次")
    archive_code: Optional[str] = Field(default=None, max_length=100, description="档案编号")
    archive_title: Optional[str] = Field(default=None, max_length=200, description="档案标题")
    datasource: str = Field(max_length=20, description="数据来源：1100/2020/1910")
    page_count: int = Field(default=0, description="页数")
    has_file: bool = Field(default=False, description="是否有文件")
    file_status: str = Field(default=ArchiveFileStatus.PENDING, description="文件状态")
    preprocess_fail_reason: Optional[str] = Field(default=None, description="预处理失败原因")
    source_data: Optional[dict[str, Any]] = Field(default=None, sa_type=JSON, description="原始数据")


class ArchiveCreate(ArchiveBase):
    """档案创建 Schema"""
    pass


class ArchiveUpdate(SQLModel):
    """档案更新 Schema"""
    archive_type: Optional[str] = None
    archive_code: Optional[str] = None
    archive_title: Optional[str] = None
    page_count: Optional[int] = None
    has_file: Optional[bool] = None
    file_status: Optional[str] = None
    preprocess_fail_reason: Optional[str] = None


class Archive(ArchiveBase, table=True):
    """
    档案表 (bdc_archive)

    索引: PRIMARY KEY (id), INDEX (business_id), INDEX (division_id),
          INDEX (archive_type), INDEX (batch_id), INDEX (file_status)
    """
    __tablename__ = "bdc_archive"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="更新时间"
    )
    is_deleted: bool = Field(default=False, index=True, description="是否删除")
    deleted_at: Optional[datetime] = Field(default=None, description="删除时间")


# ============================================================================
# 档案文件表 (bdc_archive_file)
# ============================================================================

class ArchiveFileBase(SQLModel):
    """文件基础属性"""
    division_id: int = Field(default=0, description="所属区县")
    archive_id: int = Field(description="档案ID")
    file_uuid: str = Field(max_length=100, description="文件UUID")
    file_name: str = Field(max_length=255, description="原始文件名")
    file_path: Optional[str] = Field(default=None, max_length=500, description="存储路径")
    file_size: Optional[int] = Field(default=None, description="文件大小（字节）")
    file_type: Optional[str] = Field(default=None, max_length=50, description="文件类型")
    page_number: int = Field(default=1, description="页码")
    width: Optional[int] = Field(default=None, description="图片宽度")
    height: Optional[int] = Field(default=None, description="图片高度")
    dpi: Optional[int] = Field(default=None, description="DPI")
    is_preprocessed: bool = Field(default=False, description="是否已预处理")
    preprocess_params: Optional[dict[str, Any]] = Field(default=None, sa_type=JSON, description="预处理参数")
    storage_location: Optional[str] = Field(default=None, max_length=50, description="存储位置")
    instid: Optional[int] = Field(default=None, description="老系统实例ID")
    itemid: Optional[int] = Field(default=None, description="材料项ID")
    itemname: Optional[str] = Field(default=None, max_length=200, description="材料项名称")
    showname: Optional[str] = Field(default=None, max_length=500, description="图片/材料展示名")
    pageno: int = Field(default=1, description="老系统页码")
    imgno: Optional[str] = Field(default=None, max_length=100, description="档案识别编号")
    cred_id: Optional[int] = Field(default=None, description="证件类型编号")
    cred_name: Optional[str] = Field(default=None, max_length=200, description="证件名称")
    ocr_img_type: Optional[str] = Field(default=None, max_length=50, description="OCR档案类型")
    dyid: Optional[str] = Field(default=None, max_length=100, description="单元ID")
    img_urls: Optional[str] = Field(default=None, description="原始图片URL")
    ocr_type: Optional[int] = Field(default=None, description="OCR类型")
    has_task: bool = Field(default=False, description="是否已生成OCR任务")
    img_width: Optional[int] = Field(default=None, description="图片宽度")
    img_height: Optional[int] = Field(default=None, description="图片高度")
    batch_no: Optional[str] = Field(default=None, max_length=100, description="老系统批次号")


class ArchiveFileCreate(ArchiveFileBase):
    """文件创建 Schema"""
    pass


class ArchiveFileUpdate(SQLModel):
    """文件更新 Schema"""
    file_path: Optional[str] = None
    file_size: Optional[int] = None
    width: Optional[int] = None
    height: Optional[int] = None
    dpi: Optional[int] = None
    is_preprocessed: Optional[bool] = None
    preprocess_params: Optional[dict[str, Any]] = None
    storage_location: Optional[str] = None
    instid: Optional[int] = None
    itemid: Optional[int] = None
    itemname: Optional[str] = None
    showname: Optional[str] = None
    pageno: Optional[int] = None
    imgno: Optional[str] = None
    cred_id: Optional[int] = None
    cred_name: Optional[str] = None
    ocr_img_type: Optional[str] = None
    dyid: Optional[str] = None
    img_urls: Optional[str] = None
    ocr_type: Optional[int] = None
    has_task: Optional[bool] = None
    img_width: Optional[int] = None
    img_height: Optional[int] = None
    batch_no: Optional[str] = None


class ArchiveFile(ArchiveFileBase, table=True):
    """
    档案文件表 (bdc_archive_file)

    索引: PRIMARY KEY (id), UNIQUE (file_uuid), INDEX (archive_id),
          INDEX (is_preprocessed)
    """
    __tablename__ = "bdc_archive_file"
    __table_args__ = (
        Index('idx_archive_file_batch_preprocess', 'archive_id', 'is_preprocessed', 'is_deleted'),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="更新时间"
    )
    is_deleted: bool = Field(default=False, index=True, description="是否删除")
    deleted_at: Optional[datetime] = Field(default=None, description="删除时间")


# ============================================================================
# 数据源表 (bdc_data_source)
# ============================================================================


class DataSourceBase(SQLModel):
    """数据源基础属性"""
    source_name: str = Field(max_length=100, description="数据源名称")
    db_type: str = Field(max_length=20, description="数据库类型：oracle/sqlserver/postgresql/mysql")
    host: Optional[str] = Field(default=None, max_length=255, description="主机地址")
    port: Optional[int] = Field(default=None, description="端口")
    database_name: Optional[str] = Field(default=None, max_length=100, description="数据库名")
    username: Optional[str] = Field(default=None, max_length=100, description="用户名")
    password_enc: Optional[str] = Field(default=None, max_length=255, description="密码（加密）")
    connection_url: Optional[str] = Field(default=None, max_length=500, description="完整连接URL")
    schema_name: Optional[str] = Field(default=None, max_length=100, description="Schema名称")
    is_active: bool = Field(default=True, description="是否启用")
    description: Optional[str] = Field(default=None, description="描述")


class DataSource(DataSourceBase, table=True):
    """
    数据源表 (bdc_data_source)

    索引: PRIMARY KEY (id), INDEX (db_type), INDEX (is_active)
    """
    __tablename__ = "bdc_data_source"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="更新时间"
    )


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
    params_schema: Optional[dict[str, Any]] = Field(default=None, sa_type=JSON, description="参数Schema定义")
    result_schema: Optional[dict[str, Any]] = Field(default=None, sa_type=JSON, description="结果Schema定义")
    description: Optional[str] = Field(default=None, description="描述")
    is_active: bool = Field(default=True, description="是否启用")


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


# ============================================================================
# 业务来源表 (bdc_business_source)
# ============================================================================

class BusinessSourceBase(SQLModel):
    """业务来源基础属性"""
    batch_id: int = Field(description="批次ID")
    business_id: str = Field(max_length=100, description="业务号")
    business_type: str = Field(max_length=50, description="业务类型")
    datasource: str = Field(max_length=20, description="数据来源")
    dyid: Optional[str] = Field(default=None, max_length=100, description="登记系统DYID")
    maintype_id: Optional[str] = Field(default=None, max_length=50, description="主类型ID")
    maintype_name: Optional[str] = Field(default=None, max_length=100, description="主类型名称")
    subtype_id: Optional[str] = Field(default=None, max_length=50, description="子类型ID")
    subtype_name: Optional[str] = Field(default=None, max_length=100, description="子类型名称")
    is_archive_gen: bool = Field(default=False, description="是否已生成档案")
    division_id: int = Field(description="所属区县")
    source_data: Optional[dict[str, Any]] = Field(default=None, sa_type=JSON, description="原始数据")
    batch_no: Optional[str] = Field(default=None, max_length=100, description="老系统批次号")
    bizno: Optional[str] = Field(default=None, max_length=100, description="业务编号展示值")
    main_type_name: Optional[str] = Field(default=None, max_length=200, description="业务大类名称")
    is_finish: bool = Field(default=False, description="是否完成图片初始化")
    legacy_source_id: Optional[str] = Field(default=None, max_length=100, description="老系统来源主键或导入标识")


class BusinessSourceCreate(BusinessSourceBase):
    """业务来源创建 Schema"""
    pass


class BusinessSourceUpdate(SQLModel):
    """业务来源更新 Schema"""
    maintype_id: Optional[str] = None
    maintype_name: Optional[str] = None
    subtype_id: Optional[str] = None
    subtype_name: Optional[str] = None
    is_archive_gen: Optional[bool] = None
    batch_no: Optional[str] = None
    bizno: Optional[str] = None
    main_type_name: Optional[str] = None
    is_finish: Optional[bool] = None
    legacy_source_id: Optional[str] = None


class BusinessSource(BusinessSourceBase, table=True):
    """
    业务来源表 (bdc_business_source)

    索引: PRIMARY KEY (id), UNIQUE (batch_id, business_id, datasource),
          INDEX (batch_id), INDEX (business_id), INDEX (division_id)
    """
    __tablename__ = "bdc_business_source"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc,
        description="更新时间"
    )
    is_deleted: bool = Field(default=False, index=True, description="是否删除")
    deleted_at: Optional[datetime] = Field(default=None, description="删除时间")


# ============================================================================
# 档案类型表 (bdc_archive_type) - 只读，用于类型解析
# ============================================================================


class ArchiveType(SQLModel, table=True):
    """
    档案类型表 (bdc_archive_type) - 只读引用

    主定义在 main-api，此处仅用于跨服务类型解析。
    """
    __tablename__ = "bdc_archive_type"

    id: Optional[int] = Field(default=None, primary_key=True)
    type_code: str = Field(max_length=50, description="类型编码")
    type_name: str = Field(max_length=100, description="类型名称")
    is_active: bool = Field(default=True, description="是否启用")
    division_id: Optional[int] = Field(default=None, description="所属区县")
