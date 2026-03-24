"""统一响应 Schema

标准 API 响应格式：
{
    "success": bool,
    "data": Any,
    "message": str,
    "code": int
}
"""

from typing import Any, Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ResponseModel(BaseModel, Generic[T]):
    """统一响应模型

    所有 API 响应使用此格式
    """

    success: bool
    data: T | None = None
    message: str = "Success"
    code: int = 200


class ResponseCode:
    """HTTP 响应码和业务码定义"""

    # Success
    OK = 200
    CREATED = 201
    ACCEPTED = 202
    NO_CONTENT = 204

    # Client Error
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    CONFLICT = 409
    UNPROCESSABLE_ENTITY = 422
    PAYLOAD_TOO_LARGE = 413

    # Server Error
    INTERNAL_SERVER_ERROR = 500
    BAD_GATEWAY = 502
    SERVICE_UNAVAILABLE = 503


def success_response[T](data: T, message: str = "Success", code: int = 200) -> ResponseModel[T]:
    """构建成功响应"""
    return ResponseModel(success=True, data=data, message=message, code=code)


def error_response(message: str, code: int = 400) -> ResponseModel[None]:
    """构建错误响应"""
    return ResponseModel(success=False, data=None, message=message, code=code)
