"""
档案管理模块 - Pydantic Schema

定义档案管理相关的 API 请求/响应数据结构
"""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


# ============================================================================
# ArchiveBatch (档案批次) Schema
# ============================================================================

class ArchiveBatchResponse(BaseModel):
    """批次响应"""
    id: int
    batch_no: str
    batch_name: str
    division_id: int
    data_source_id: Optional[int] = None
    data_source_sql_id: Optional[int] = None
    source_type: str
    archive_type: Optional[str] = None
    archive_type_name: Optional[str] = None
    query_conditions: Optional[dict[str, Any]] = None
    total_count: int
    status: str
    created_by: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    # 统计字段
    processed_count: int = 0
    success_count: int = 0
    failed_count: int = 0
    no_file_count: int = 0
    last_progress_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ArchiveBatchCreateRequest(BaseModel):
    """批次创建请求"""
    batch_name: str = Field(max_length=200, description="批次名称")
    division_id: int = Field(description="所属区县")
    data_source_id: Optional[int] = Field(default=None, description="数据源ID")
    data_source_sql_id: Optional[int] = Field(default=None, description="SQL模板ID")
    source_type: str = Field(description="数据来源：1100/2020/1910")
    archive_type: Optional[str] = Field(default=None, max_length=50, description="档案类型编码")
    archive_type_name: Optional[str] = Field(default=None, max_length=100, description="档案类型名称")
    query_conditions: Optional[dict[str, Any]] = Field(default=None, description="查询条件")
    total_count: int = Field(default=0, description="档案总数")


class ArchiveBatchUpdateRequest(BaseModel):
    """批次更新请求"""
    batch_name: Optional[str] = None
    total_count: Optional[int] = None
    status: Optional[str] = None
    query_conditions: Optional[dict[str, Any]] = None


# ============================================================================
# Archive (档案) Schema
# ============================================================================

class ArchiveResponse(BaseModel):
    """档案响应"""
    id: int
    business_id: str
    business_type: str
    division_id: int
    archive_type: str
    archive_type_name: Optional[str] = None
    batch_id: Optional[int] = None
    archive_code: Optional[str] = None
    archive_title: Optional[str] = None
    datasource: str
    page_count: int
    has_file: bool
    file_status: str
    preprocess_fail_reason: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ArchiveCreateRequest(BaseModel):
    """档案创建请求"""
    business_id: str = Field(max_length=100, description="业务号")
    business_type: str = Field(max_length=50, description="业务类型")
    division_id: int = Field(description="所属区县")
    archive_type: str = Field(max_length=50, description="档案类型编码")
    archive_type_name: Optional[str] = Field(default=None, max_length=100, description="档案类型名称")
    batch_id: Optional[int] = Field(default=None, description="所属批次")
    archive_code: Optional[str] = Field(default=None, max_length=100, description="档案编号")
    archive_title: Optional[str] = Field(default=None, max_length=200, description="档案标题")
    datasource: str = Field(max_length=20, description="数据来源")
    source_data: Optional[dict[str, Any]] = Field(default=None, description="原始数据")


class ArchiveUpdateRequest(BaseModel):
    """档案更新请求"""
    archive_type: Optional[str] = None
    archive_type_name: Optional[str] = None
    archive_code: Optional[str] = None
    archive_title: Optional[str] = None
    page_count: Optional[int] = None
    has_file: Optional[bool] = None
    file_status: Optional[str] = None
    preprocess_fail_reason: Optional[str] = None


# ============================================================================
# ArchiveFile (档案文件) Schema
# ============================================================================

class ArchiveFileResponse(BaseModel):
    """文件响应"""
    id: int
    division_id: int
    archive_id: int
    file_uuid: str
    file_name: str
    file_path: Optional[str] = None
    file_size: Optional[int] = None
    file_type: Optional[str] = None
    page_number: int
    width: Optional[int] = None
    height: Optional[int] = None
    dpi: Optional[int] = None
    is_preprocessed: bool
    storage_location: Optional[str] = None
    instid: Optional[int] = None
    itemid: Optional[int] = None
    itemname: Optional[str] = None
    showname: Optional[str] = None
    pageno: int = 1
    imgno: Optional[str] = None
    cred_id: Optional[int] = None
    cred_name: Optional[str] = None
    ocr_img_type: Optional[str] = None
    dyid: Optional[str] = None
    img_urls: Optional[str] = None
    ocr_type: Optional[int] = None
    has_task: bool = False
    img_width: Optional[int] = None
    img_height: Optional[int] = None
    batch_no: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ArchiveFileUploadResponse(BaseModel):
    """文件上传响应"""
    file_uuid: str
    file_path: str
    file_size: int
    file_type: str
    storage_location: str = "minio"


# ============================================================================
# BusinessSource (业务来源) Schema
# ============================================================================

class BusinessSourceResponse(BaseModel):
    """业务来源响应"""
    id: int
    batch_id: int
    business_id: str
    business_type: str
    datasource: str
    dyid: Optional[str] = None
    maintype_id: Optional[str] = None
    maintype_name: Optional[str] = None
    subtype_id: Optional[str] = None
    subtype_name: Optional[str] = None
    is_archive_gen: bool
    division_id: int
    batch_no: Optional[str] = None
    bizno: Optional[str] = None
    main_type_name: Optional[str] = None
    is_finish: bool = False
    legacy_source_id: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class BusinessSourceCreateRequest(BaseModel):
    """业务来源创建请求"""
    business_id: str = Field(max_length=100, description="业务号")
    business_type: str = Field(max_length=50, description="业务类型")
    datasource: str = Field(max_length=20, description="数据来源")
    dyid: Optional[str] = Field(default=None, max_length=100, description="DYID")
    maintype_id: Optional[str] = Field(default=None, max_length=50, description="主类型ID")
    maintype_name: Optional[str] = Field(default=None, max_length=100, description="主类型名称")
    subtype_id: Optional[str] = Field(default=None, max_length=50, description="子类型ID")
    subtype_name: Optional[str] = Field(default=None, max_length=100, description="子类型名称")
    source_data: Optional[dict[str, Any]] = Field(default=None, description="原始数据")
    batch_no: Optional[str] = Field(default=None, max_length=100, description="老系统批次号")
    bizno: Optional[str] = Field(default=None, max_length=100, description="业务编号展示值")
    main_type_name: Optional[str] = Field(default=None, max_length=200, description="业务大类名称")
    is_finish: bool = Field(default=False, description="是否完成图片初始化")
    legacy_source_id: Optional[str] = Field(default=None, max_length=100, description="老系统来源主键或导入标识")


# ============================================================================
# 分页 Schema
# ============================================================================

class PaginatedArchiveBatchResponse(BaseModel):
    """档案批次分页响应"""
    total: int
    page: int
    page_size: int
    total_pages: int
    items: list[ArchiveBatchResponse]


class PaginatedArchiveResponse(BaseModel):
    """档案分页响应"""
    total: int
    page: int
    page_size: int
    total_pages: int
    items: list[ArchiveResponse]


class PaginatedArchiveFileResponse(BaseModel):
    """档案文件分页响应"""
    total: int
    page: int
    page_size: int
    total_pages: int
    items: list["ArchiveFileResponse"]


class PaginatedBusinessSourceResponse(BaseModel):
    """业务来源分页响应"""
    total: int
    page: int
    page_size: int
    total_pages: int
    items: list[BusinessSourceResponse]


# ============================================================================
# MQ 发布响应
# ============================================================================

class PublishTaskResponse(BaseModel):
    """发布任务响应"""
    success: bool
    message: str
    queue_name: Optional[str] = None


# ============================================================================
# 批量操作 Schema
# ============================================================================

class BatchDeleteRequest(BaseModel):
    """批量删除请求"""
    archive_ids: list[int] = Field(description="要删除的档案ID列表")


class BatchDeleteResponse(BaseModel):
    """批量删除响应"""
    success: bool
    message: str
    deleted_count: int = 0
    failed_ids: list[int] = Field(default_factory=list)


class BatchDownloadRequest(BaseModel):
    """批量下载请求"""
    archive_ids: list[int] = Field(description="要下载的档案ID列表")


# ============================================================================
# 批次操作 Schema
# ============================================================================

class BatchStatusUpdateRequest(BaseModel):
    """批次状态更新请求"""
    status: str = Field(description="新状态：PENDING/PROCESSING/COMPLETED/FAILED")


class BatchImportResponse(BaseModel):
    """批次导入响应"""
    success: bool
    message: str
    imported_count: int = 0
    failed_count: int = 0
    failed_business_ids: list[str] = Field(default_factory=list)


class BatchTriggerResponse(BaseModel):
    """批次触发响应"""
    success: bool
    message: str
    triggered_count: int = 0


# ============================================================================
# 档案预处理 Schema
# ============================================================================

class ArchivePreprocessRequest(BaseModel):
    """档案预处理请求"""
    preprocess_type: str = Field(
        default="all",
        description="预处理类型：pdf_to_image/image_compress/all"
    )
    dpi: Optional[int] = Field(default=None, description="输出 DPI")
    quality: Optional[int] = Field(default=None, description="压缩质量 (1-100)")
    force: bool = Field(default=False, description="是否强制重处理已预处理的文件")


class BatchPreprocessRequest(BaseModel):
    """批量预处理请求"""
    archive_ids: list[int] = Field(description="要预处理的档案ID列表")
    preprocess_type: str = Field(
        default="all",
        description="预处理类型：pdf_to_image/image_compress/all"
    )
    dpi: Optional[int] = Field(default=None, description="输出 DPI")
    quality: Optional[int] = Field(default=None, description="压缩质量 (1-100)")
    force: bool = Field(default=False, description="是否强制重处理已预处理的文件")


class ArchivePreprocessResponse(BaseModel):
    """预处理响应"""
    success: bool
    message: str
    file_id: Optional[int] = None
    is_preprocessed: bool = False


class BatchPreprocessResponse(BaseModel):
    """批量预处理响应"""
    success: bool
    message: str
    processed_count: int = 0
    failed_count: int = 0
    failed_archive_ids: list[int] = Field(default_factory=list)


# ============================================================================
# 外部数据源导入 Schema
# ============================================================================

class DataSourcePreviewRequest(BaseModel):
    """数据源预览请求"""
    data_source_id: int = Field(description="数据源ID")
    sql_content: str = Field(description="SQL查询语句（使用别名映射）")
    division_id: int = Field(description="所属区县ID")
    query_conditions: Optional[dict[str, Any]] = Field(default=None, description="额外查询条件")


class DataSourcePreviewResponse(BaseModel):
    """数据源预览响应"""
    success: bool
    message: str
    sample_data: list[dict[str, Any]] = Field(default_factory=list, description="样本数据（最多10条）")
    total_count: int = Field(default=0, description="预估总数")
    alias_mapping: dict[str, str] = Field(default_factory=dict, description="别名映射")
    missing_required: list[str] = Field(default_factory=list, description="缺失的必需别名")


class DataSourceImportRequest(BaseModel):
    """数据源导入请求"""
    data_source_id: int = Field(description="数据源ID")
    sql_content: str = Field(description="SQL查询语句（使用别名映射）")
    division_id: int = Field(description="所属区县ID")
    query_conditions: Optional[dict[str, Any]] = Field(default=None, description="额外查询条件")


# ============================================================================
# 批次统计 Schema
# ============================================================================

class BatchStatsResponse(BaseModel):
    """批次统计响应"""
    batch_id: int = Field(description="批次ID")
    business_count: int = Field(default=0, description="业务来源数量")
    archive_type_count: int = Field(default=0, description="档案类型数量")
    file_count: int = Field(default=0, description="文件总数")
    preprocessed_count: int = Field(default=0, description="已预处理文件数")
    pending_count: int = Field(default=0, description="待处理文件数")
    failed_count: int = Field(default=0, description="预处理失败数")
    no_file_count: int = Field(default=0, description="无档案文件数")
    version: str = Field(default="", description="版本号，用于前端判断是否更新")

    model_config = {"from_attributes": True}
