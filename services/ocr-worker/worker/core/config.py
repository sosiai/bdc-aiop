"""
OCR Worker 配置
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_ignore_empty=True,
        extra="ignore",
    )

    # Database
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "bdc_aiop"

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # RabbitMQ
    RABBITMQ_HOST: str = "localhost"
    RABBITMQ_PORT: int = 5672
    RABBITMQ_USER: str = "guest"
    RABBITMQ_PASSWORD: str = "guest"
    RABBITMQ_VHOST: str = "/"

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

    # Ollama
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5vl:7b"

    # PP-OCRv6 Studio
    PPOCRV6_BASE_URL: str = "http://localhost:8765"

    # Internal OCR (院内 OCR 模型 HTTP 接口)
    INTERNAL_OCR_ENDPOINT: str = "http://localhost:8080/api/ocr/recognize"

    # PaddleOCR HTTP Server
    PADDLEOCR_SERVER_URL: str = "http://localhost:8860/ocr"

    # Aliyun OCR (阿里云 OCR)
    ALIYUN_ACCESS_KEY_ID: str = ""
    ALIYUN_ACCESS_KEY_SECRET: str = ""
    ALIYUN_REGION: str = "cn-shanghai"
    ALIYUN_OCR_ENDPOINT: str = "ocr.cn-shanghai.aliyuncs.com"

    # OCR Settings
    OCR_TIMEOUT: int = 900
    OCR_MAX_RETRIES: int = 3
    OCR_MAX_IMGS_PER_REQUEST: int = 10  # 每次 recognize() 调用的最大图片数（来自 bdc_ocr_v1.7）

    # MinIO
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET: str = "archive"
    MINIO_SECURE: bool = False

    # Image Compression
    IMAGE_COMPRESS_ENABLED: bool = True
    IMAGE_RESIZE_THRESHOLD: int = 0  # 0 表示不缩小
    IMAGE_RESIZE_RATIO: float = 0.5
    IMAGE_TARGET_REDUCTION: float = 0.5
    IMAGE_JPEG_QUALITY: int = 85

    # PDF Conversion
    PDF_DPI: int = 300
    PDF_FORMAT: str = "PNG"
    PDF_JPEG_QUALITY: int = 95
    PDF_TIMEOUT: int = 60

    # OCR API (for result callback)
    OCR_API_URL: str = "http://localhost:8001"


settings = Settings()
