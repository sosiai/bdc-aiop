"""
Archive-API 存储模块

MinIO/OSS 对象存储封装
"""

import io
import uuid
from typing import BinaryIO

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

from app.core.config import settings


class StorageManager:
    """存储管理器，支持 MinIO 和 OSS"""

    def __init__(self):
        """初始化存储客户端"""
        self.s3_client = boto3.client(
            "s3",
            endpoint_url=f"http{'s' if settings.MINIO_SECURE else ''}://{settings.MINIO_ENDPOINT}",
            aws_access_key_id=settings.MINIO_ACCESS_KEY,
            aws_secret_access_key=settings.MINIO_SECRET_KEY,
            config=Config(signature_version="s3v4"),
        )
        self.bucket = settings.MINIO_BUCKET
        self.available = True
        try:
            self._ensure_bucket_exists()
        except Exception:
            self.available = False

    def _ensure_bucket_exists(self) -> None:
        """确保 bucket 存在"""
        try:
            self.s3_client.head_bucket(Bucket=self.bucket)
        except ClientError:
            try:
                self.s3_client.create_bucket(Bucket=self.bucket)
            except ClientError:
                pass  # Bucket 已存在或权限不足

    def upload_file(
        self,
        file_data: BinaryIO,
        filename: str,
        content_type: str | None = None,
        folder: str = "archives",
    ) -> str:
        """
        上传文件到存储

        Args:
            file_data: 文件数据
            filename: 原始文件名
            content_type: MIME 类型
            folder: 存储文件夹

        Returns:
            存储路径
        """
        if not self.available:
            raise RuntimeError("object storage is unavailable")
        # 生成唯一文件名
        ext = filename.rsplit(".", 1)[-1] if "." in filename else ""
        unique_name = f"{uuid.uuid4().hex}.{ext}" if ext else uuid.uuid4().hex

        # 构建对象键
        object_key = f"{folder}/{unique_name}"

        # 上传
        extra_args = {}
        if content_type:
            extra_args["ContentType"] = content_type

        self.s3_client.put_object(
            Bucket=self.bucket,
            Key=object_key,
            Body=file_data,
            **extra_args,
        )

        return object_key

    def upload_bytes(
        self,
        data: bytes,
        filename: str,
        content_type: str | None = None,
        folder: str = "archives",
    ) -> str:
        """上传字节数据"""
        return self.upload_file(
            file_data=io.BytesIO(data),
            filename=filename,
            content_type=content_type,
            folder=folder,
        )

    def download_file(self, object_key: str) -> bytes:
        """下载文件"""
        if not self.available:
            raise RuntimeError("object storage is unavailable")
        response = self.s3_client.get_object(
            Bucket=self.bucket,
            Key=object_key,
        )
        return response["Body"].read()

    def delete_file(self, object_key: str) -> bool:
        """删除文件"""
        if not self.available:
            return False
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket,
                Key=object_key,
            )
            return True
        except ClientError:
            return False

    def get_presigned_url(self, object_key: str, expires_in: int = 3600) -> str:
        """获取预签名 URL"""
        if not self.available:
            raise RuntimeError("object storage is unavailable")
        return self.s3_client.generate_presigned_url(
            "get_object",
            Params={
                "Bucket": self.bucket,
                "Key": object_key,
            },
            ExpiresIn=expires_in,
        )

    def file_exists(self, object_key: str) -> bool:
        """检查文件是否存在"""
        if not self.available:
            return False
        try:
            self.s3_client.head_object(
                Bucket=self.bucket,
                Key=object_key,
            )
            return True
        except ClientError:
            return False


# 全局存储管理器实例
storage_manager = StorageManager()
