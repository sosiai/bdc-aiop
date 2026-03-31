"""
Interface Config 客户端

从 bdc_interface_config 表查询接口配置
由于 ocr-api 和 main-api 共享同一个数据库，直接使用 SQLModel 查询
"""
import json
from datetime import datetime
from typing import Any
from urllib.parse import urlparse

from sqlalchemy import JSON
from sqlalchemy.types import TypeDecorator
from sqlmodel import Field, SQLModel, select


class JSONType(TypeDecorator):
    """JSON类型适配器"""
    impl = JSON
    cache_ok = True

    def process_result_value(self, value, dialect):
        if value is not None:
            return value
        return None


class InterfaceConfig(SQLModel, table=True):
    """接口配置表"""
    __tablename__ = "bdc_interface_config"

    id: int | None = Field(default=None, primary_key=True)
    interface_code: str = Field(max_length=50, nullable=False)
    interface_name: str = Field(max_length=100, nullable=False)
    interface_type: str = Field(max_length=20, nullable=False)
    endpoint_url: str = Field(max_length=500, nullable=False)
    request_method: str = Field(max_length=10, nullable=False)
    request_headers: dict[str, Any] | None = Field(default=None, sa_type=JSONType())
    auth_type: str | None = Field(default=None, max_length=20)
    auth_config: dict[str, Any] | None = Field(default=None, sa_type=JSONType())
    timeout_seconds: int = Field(default=30, nullable=False)
    retry_count: int = Field(default=3, nullable=False)
    is_active: bool = Field(default=True, nullable=False)
    created_at: datetime | None = None
    updated_at: datetime | None = None


# 默认的 OCR Flow 接口编码
DEFAULT_OCR_FLOW_INTERFACE_CODE = "OCR_FLOW_HTTP"


async def get_interface_config_by_code(session, interface_code: str) -> InterfaceConfig | None:
    """
    根据接口编码获取接口配置

    Args:
        session: 数据库会话
        interface_code: 接口编码

    Returns:
        InterfaceConfig 或 None
    """
    stmt = select(InterfaceConfig).where(
        InterfaceConfig.interface_code == interface_code,
        InterfaceConfig.is_active == True
    )
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def get_ocr_flow_config(session) -> dict[str, Any] | None:
    """
    获取 OCR Flow 接口配置

    Args:
        session: 数据库会话

    Returns:
        OCR Flow 配置字典，包含：
        - api_url: API 地址
        - bearer_token: Bearer Token
        - flow_id: 流程 ID（从 endpoint_url 或 auth_config 中解析）
        - timeout: 超时秒数
        - max_retries: 最大重试次数
        - system_env: 系统环境变量（从 request_headers 中解析）
        - heartbeat_enabled: 是否启用心跳保活
        - heartbeat_url: 心跳 URL（可选）
    """
    config = await get_interface_config_by_code(session, DEFAULT_OCR_FLOW_INTERFACE_CODE)
    if not config:
        return None

    # 解析 bearer_token
    bearer_token = ""
    if config.auth_config:
        bearer_token = config.auth_config.get("bearer_token", "")

    # 解析 flow_id（从 endpoint_url 中提取，或使用默认）
    flow_id = config.auth_config.get("flow_id", "default_flow") if config.auth_config else "default_flow"

    # 解析 system_env（从 request_headers 中提取）
    system_env = None
    if config.request_headers:
        system_env_str = config.request_headers.get("systemEnv", "{}")
        if isinstance(system_env_str, str):
            try:
                system_env = json.loads(system_env_str)
            except json.JSONDecodeError:
                system_env = {}
        else:
            system_env = system_env_str

    # 解析心跳配置（OCR Flow 会话保活）
    heartbeat_enabled = config.auth_config.get("heartbeat_enabled", False) if config.auth_config else False
    heartbeat_url = config.auth_config.get("heartbeat_url", "") if config.auth_config else ""

    # 如果未配置心跳 URL，从 api_url 推导
    if heartbeat_enabled and not heartbeat_url:
        parsed = urlparse(config.endpoint_url)
        heartbeat_url = f"{parsed.scheme}://{parsed.netloc}/health"

    return {
        "api_url": config.endpoint_url,
        "bearer_token": bearer_token,
        "flow_id": flow_id,
        "timeout": config.timeout_seconds,
        "max_retries": config.retry_count,
        "system_env": system_env or {},
        "heartbeat_enabled": heartbeat_enabled,
        "heartbeat_url": heartbeat_url,
    }
