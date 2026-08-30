from typing import Annotated, Any, Literal

from pydantic import AnyUrl, BeforeValidator, PostgresDsn, computed_field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def parse_cors(v: Any) -> list[str] | str:
    if isinstance(v, str) and not v.startswith("["):
        return [i.strip() for i in v.split(",") if i.strip()]
    elif isinstance(v, list | str):
        return v
    raise ValueError(v)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file="../.env",
        env_ignore_empty=True,
        extra="ignore",
    )

    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "BDC-AIOP OCR API"

    # CORS
    BACKEND_CORS_ORIGINS: Annotated[
        list[AnyUrl] | str, BeforeValidator(parse_cors)
    ] = []

    @computed_field
    @property
    def all_cors_origins(self) -> list[str]:
        return [str(origin).rstrip("/") for origin in self.BACKEND_CORS_ORIGINS]

    # Database
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "bdc_aiop"

    @computed_field
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> PostgresDsn:
        return PostgresDsn.build(
            scheme="postgresql+asyncpg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_SERVER,
            port=self.POSTGRES_PORT,
            path=self.POSTGRES_DB,
        )

    @computed_field
    @property
    def SYNC_DATABASE_URI(self) -> str:
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # RabbitMQ
    RABBITMQ_HOST: str = "localhost"
    RABBITMQ_PORT: int = 5672
    RABBITMQ_USER: str = "guest"
    RABBITMQ_PASSWORD: str = "guest"
    RABBITMQ_VHOST: str = "/"

    @computed_field
    @property
    def RABBITMQ_URL(self) -> str:
        return (
            f"amqp://{self.RABBITMQ_USER}:{self.RABBITMQ_PASSWORD}"
            f"@{self.RABBITMQ_HOST}:{self.RABBITMQ_PORT}/{self.RABBITMQ_VHOST}"
        )

    # OCR Queues
    OCR_QUEUE_HIGH: str = "ocr.priority.high"
    OCR_QUEUE_NORMAL: str = "ocr.priority.normal"
    OCR_QUEUE_LOW: str = "ocr.priority.low"
    OCR_QUEUE_RESULT: str = "ocr.result"
    OCR_QUEUE_HEALTH: str = "ocr.worker.health"
    OCR_QUEUE_DLQ: str = "ocr.dlq"

    # Archive API (for cross-service communication)
    ARCHIVE_API_URL: str = "http://localhost:8002"

    # Main API (for cross-service communication like email)
    MAIN_API_URL: str = "http://localhost:8000"

    # 校验配置
    VERIFICATION_CONFIDENCE_THRESHOLD: float = 0.85
    VERIFICATION_SAMPLE_RATE: float = 0.1

    # OCR Flow topic exchange 消费（bdc_ocr_v1.7 兼容模式）
    # 设为 True 时同时启动 topic exchange 消费者
    ENABLE_TOPIC_EXCHANGE_CONSUMER: bool = False
    OCR_TOPIC_EXCHANGE: str = "bdc.dpclean.ocr.res.topic"
    OCR_TOPIC_RESULT_QUEUE: str = "bdc.dp.ocr.result"

    # img_type → 队列名映射（JSON 字符串，可通过环境变量覆盖）
    # 例如：'{"djsqs": "ocr.task.djsqs", "xfwqz": "ocr.task.xfwqz"}'
    # 未配置的 img_type 使用对应优先级队列（OCR_QUEUE_HIGH/NORMAL/LOW）
    OCR_IMG_TYPE_QUEUE_MAP: dict = {}

    # 按档案类型差异化 OCR 处理配置（JSON 字符串，可通过环境变量覆盖）
    # 例如：'{"djsqs": {"max_imgs_per_request": 5}, "qz": {"max_retries": 5}}'
    # 未配置的档案类型使用 worker 全局默认值
    OCR_PROCESSING_CONFIG_BY_TYPE: dict = {}

    # 定时调度
    ENABLE_SCHEDULER: bool = False
    LOOKUP_SCHEDULE_INTERVAL_MINUTES: int = 5
    ORI_FILL_SCHEDULE_INTERVAL_MINUTES: int = 10


def get_ocr_processing_config(archive_type: str | None) -> dict:
    """
    获取指定档案类型的 OCR 处理配置

    返回的 dict 可包含: max_imgs_per_request, max_retries, timeout
    未配置的档案类型返回空 dict
    """
    if not archive_type:
        return {}
    return settings.OCR_PROCESSING_CONFIG_BY_TYPE.get(archive_type, {})


settings = Settings()
