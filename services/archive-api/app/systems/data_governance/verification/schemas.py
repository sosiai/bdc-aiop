"""
Verification 验证任务 Pydantic Schemas
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class VerificationTaskResponse(BaseModel):
    """验证任务响应"""
    id: int
    division_id: int
    validation_id: int
    archive_id: int
    field_name: str
    ocr_value: str
    confidence: float
    verification_type: str = "LOW_CONFIDENCE"
    verified_value: Optional[str] = None
    status: str
    verified_by: Optional[int] = None
    verified_at: Optional[datetime] = None
    notes: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class VerificationTaskCreate(BaseModel):
    """创建验证任务"""
    division_id: int = Field(default=0, description="所属区县ID")
    validation_id: int = Field(description="关联的验证任务ID")
    archive_id: int = Field(description="档案ID")
    field_name: str = Field(max_length=100, description="字段名称")
    ocr_value: str = Field(description="OCR识别值")
    confidence: float = Field(description="置信度", ge=0.0, le=1.0)
    verification_type: str = Field(
        default="LOW_CONFIDENCE",
        description="校验类型: LOW_CONFIDENCE/SAMPLE/FULL"
    )


class VerificationTaskUpdate(BaseModel):
    """更新验证任务"""
    verified_value: Optional[str] = Field(default=None, description="校验后确认的值")
    status: str = Field(default="pending", description="状态: pending/verified/rejected")
    notes: Optional[str] = Field(default=None, description="备注")


class VerificationQueueResponse(BaseModel):
    """验证队列响应"""
    total: int
    page: int
    page_size: int
    total_pages: int
    items: List[VerificationTaskResponse]
