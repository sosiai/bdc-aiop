"""
文件处理工具

提供文件类型检测、MinIO 上传等功能
"""
import io
import logging
import uuid
from datetime import timedelta
from typing import Optional

logger = logging.getLogger(__name__)

# 文件魔数
PDF_MAGIC = b"%PDF"
JPEG_MAGIC = b"\xff\xd8\xff"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
GIF_MAGIC = b"GIF87a"
BMP_MAGIC = b"BM"
TIFF_BE_MAGIC = b"\x4d\x4d\x00\x2a"
TIFF_LE_MAGIC = b"\x49\x49\x2a\x00"
WEBP_MAGIC = b"RIFF"


def detect_file_type(content: bytes) -> str:
    """
    根据文件内容检测文件类型

    Args:
        content: 文件二进制流

    Returns:
        文件类型: pdf, jpeg, png, gif, bmp, tiff, webp, unknown
    """
    if not content or len(content) < 4:
        return "unknown"

    if content.startswith(PDF_MAGIC):
        return "pdf"
    elif content.startswith(JPEG_MAGIC):
        return "jpeg"
    elif content.startswith(PNG_MAGIC):
        return "png"
    elif content.startswith(GIF_MAGIC):
        return "gif"
    elif content.startswith(BMP_MAGIC):
        return "bmp"
    elif content.startswith(TIFF_BE_MAGIC) or content.startswith(TIFF_LE_MAGIC):
        return "tiff"
    elif content.startswith(WEBP_MAGIC):
        if len(content) >= 12 and content[8:12] == b"WEBP":
            return "webp"
    return "unknown"


def is_pdf(content: bytes) -> bool:
    """判断是否为 PDF 文件"""
    return detect_file_type(content) == "pdf"


def is_image(content: bytes) -> bool:
    """判断是否为支持的图片格式"""
    file_type = detect_file_type(content)
    return file_type in ("jpeg", "png", "gif", "bmp", "tiff", "webp")


class MinioFileClient:
    """
    MinIO 文件客户端

    用于上传和获取文件
    """

    def __init__(
        self,
        endpoint: str,
        access_key: str,
        secret_key: str,
        bucket: str,
        secure: bool = False,
    ):
        """
        初始化 MinIO 客户端

        Args:
            endpoint: MinIO 服务器地址
            access_key: Access Key
            secret_key: Secret Key
            bucket: 存储桶名称
            secure: 是否使用 HTTPS
        """
        from minio import Minio
        from minio.error import S3Error

        self.bucket = bucket
        self.client = Minio(
            endpoint=endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure,
        )

    async def upload_file(
        self,
        data: bytes,
        object_name: str,
        content_type: str = "application/octet-stream",
    ) -> bool:
        """
        上传文件到 MinIO

        Args:
            data: 文件二进制流
            object_name: 对象名称（路径）
            content_type: Content-Type

        Returns:
            是否上传成功
        """
        try:
            from io import BytesIO

            self.client.put_object(
                bucket_name=self.bucket,
                object_name=object_name,
                data=BytesIO(data),
                length=len(data),
                content_type=content_type,
            )
            logger.info(f"文件上传成功: {object_name}")
            return True
        except Exception as e:
            logger.error(f"文件上传失败: {object_name}, error={e}", exc_info=True)
            return False

    async def get_presigned_url(
        self,
        object_name: str,
        expires: int = 3600,
    ) -> Optional[str]:
        """
        获取预签名 URL

        Args:
            object_name: 对象名称
            expires: 过期时间（秒）

        Returns:
            预签名 URL，失败返回 None
        """
        try:
            url = self.client.presigned_get_object(
                bucket_name=self.bucket,
                object_name=object_name,
                expires=timedelta(seconds=expires),
            )
            return url
        except Exception as e:
            logger.error(f"获取预签名URL失败: {object_name}, error={e}", exc_info=True)
            return None

    async def file_exists(self, object_name: str) -> bool:
        """
        检查文件是否存在

        Args:
            object_name: 对象名称

        Returns:
            是否存在
        """
        try:
            self.client.stat_object(self.bucket, object_name)
            return True
        except Exception:
            return False


def generate_uuid(biz_id: str, imgno: str, page_no: int = 1) -> str:
    """
    生成 OCR 文件 UUID

    格式: {biz_id}_{imgno}_{padded_page_no}

    Args:
        biz_id: 业务ID
        imgno: 图像编号
        page_no: 页码

    Returns:
        UUID 字符串
    """
    return f"{biz_id}_{imgno}_{page_no:04d}_{uuid.uuid4().hex[:8]}"
