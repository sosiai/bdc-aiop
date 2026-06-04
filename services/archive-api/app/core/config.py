"""
Archive-API 配置模块

负责档案服务的配置管理
"""

import json
import secrets
from typing import Literal

from pydantic import Field, PostgresDsn, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Archive-API 设置"""
    model_config = SettingsConfigDict(
        env_file="../.env",
        env_ignore_empty=True,
        extra="ignore",
    )

    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "BDC-AIOP Archive-API"
    ENVIRONMENT: Literal["local", "staging", "production"] = "local"

    # PostgreSQL 配置
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "bdc_aiop"

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> PostgresDsn:
        return PostgresDsn.build(
            scheme="postgresql",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_SERVER,
            port=self.POSTGRES_PORT,
            path=self.POSTGRES_DB,
        )

    # MinIO 配置
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET: str = "archive"
    MINIO_SECURE: bool = False

    # RabbitMQ 配置
    RABBITMQ_HOST: str = "localhost"
    RABBITMQ_PORT: int = 5672
    RABBITMQ_USER: str = "guest"
    RABBITMQ_PASSWORD: str = "guest"
    RABBITMQ_VHOST: str = "/"

    @property
    def RABBITMQ_URL(self) -> str:
        return f"amqp://{self.RABBITMQ_USER}:{self.RABBITMQ_PASSWORD}@{self.RABBITMQ_HOST}:{self.RABBITMQ_PORT}/{self.RABBITMQ_VHOST}"

    # CORS 配置
    BACKEND_CORS_ORIGINS: str = '["http://localhost:5173","http://localhost:3000"]'

    @property
    def all_cors_origins(self) -> list[str]:
        try:
            return json.loads(self.BACKEND_CORS_ORIGINS) if self.BACKEND_CORS_ORIGINS else []
        except json.JSONDecodeError:
            return []

    # JWT Secret (用于内部服务通信验证)
    INTERNAL_SECRET_KEY: str = secrets.token_urlsafe(32)

    # 统计消费者配置
    ENABLE_STATS_CONSUMER: bool = Field(default=True, description="是否启动统计消息消费者")

    # 预处理配置
    PREPROCESS_DPI: int = Field(default=150, description="默认预处理 DPI")
    PREPROCESS_QUALITY: int = Field(default=85, description="默认图片压缩质量")
    PREPROCESS_MAX_WIDTH: int = Field(default=2048, description="图片最大宽度")
    PREPROCESS_MAX_HEIGHT: int = Field(default=2048, description="图片最大高度")
    PREPROCESS_OUTPUT_FORMAT: str = Field(default="JPEG", description="输出格式")


settings = Settings()
