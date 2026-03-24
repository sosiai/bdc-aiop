"""分页 Schema

分页参数和响应：
- PaginationParams: page, page_size
- PaginatedResponse: items, total, page, page_size, pages
"""

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class PaginationParams(BaseModel):
    """分页请求参数"""

    page: int = Field(default=1, ge=1, description="页码，从1开始")
    page_size: int = Field(default=20, ge=1, le=100, description="每页数量")


class PaginatedResponse(BaseModel, Generic[T]):
    """分页响应模型"""

    items: list[T] = Field(default_factory=list, description="数据项列表")
    total: int = Field(default=0, description="总数")
    page: int = Field(default=1, description="当前页码")
    page_size: int = Field(default=20, description="每页数量")
    pages: int = Field(default=0, description="总页数")

    def __init__(self, **data):
        if "page" in data and "page_size" in data and data["page_size"] > 0:
            data["pages"] = (data["total"] + data["page_size"] - 1) // data["page_size"]
        super().__init__(**data)
