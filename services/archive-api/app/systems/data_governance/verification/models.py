"""
Verification 验证任务数据模型
"""
from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


def get_datetime_utc():
    return datetime.now()


class VerificationTaskBase(SQLModel):
    """验证任务基类"""
    division_id: int = Field(default=0, description="所属区县")
    validation_id: int = Field(description="关联的验证任务ID")
    archive_id: int = Field(description="档案ID")
    field_name: str = Field(max_length=100, description="字段名称")
    ocr_value: str = Field(description="OCR识别值")
    confidence: float = Field(description="置信度", ge=0.0, le=1.0)
    verification_type: str = Field(
        default="LOW_CONFIDENCE",
        description="校验类型: LOW_CONFIDENCE(低置信度)/SAMPLE(抽样)/FULL(全量)"
    )
    verified_value: Optional[str] = Field(default=None, description="校验后确认的值")
    status: str = Field(default="pending", description="状态: pending/verified/rejected")
    verified_by: Optional[int] = Field(default=None, description="校验人ID")
    verified_at: Optional[datetime] = Field(default=None, description="校验时间")
    notes: Optional[str] = Field(default=None, description="备注")


class VerificationTask(VerificationTaskBase, table=True):
    """验证任务表"""
    __tablename__ = "bdc_verification_task"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc, description="创建时间"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=get_datetime_utc, description="更新时间"
    )
    is_deleted: bool = Field(default=False, index=True, description="是否删除")
    deleted_at: Optional[datetime] = Field(default=None, description="删除时间")
