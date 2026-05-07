"""
预处理服务模块

提供文件预处理功能：PDF转图片、图片压缩、OSS上传
"""

import io
import logging
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from app.core.storage import storage_manager
from app.core.utils.pdf_converter import PDFConverter
from app.core.utils.image_compressor import ImageCompressor, CompressionStrategy

logger = logging.getLogger(__name__)


class PreprocessType(Enum):
    """预处理类型枚举"""
    AUTO = "auto"           # 自动判断：PDF转图片，图片压缩
    PDF_ONLY = "pdf_only"   # 仅PDF转图片
    IMAGE_ONLY = "image_only"  # 仅图片压缩


@dataclass
class PreprocessMetadata:
    """预处理元数据"""
    original_size: int                  # 原始文件大小
    processed_size: int                 # 处理后文件大小
    page_count: int = 1                 # 页数
    compression_strategy: str = "none"   # 压缩策略
    preprocess_type: str = "auto"        # 预处理类型
    original_filename: str = ""         # 原始文件名


@dataclass
class PreprocessResult:
    """预处理结果"""
    stored_path: str                    # 存储路径
    metadata: PreprocessMetadata


@dataclass
class BatchPreprocessResult:
    """批量预处理结果"""
    total: int = 0
    success: int = 0
    failed: int = 0
    results: list[PreprocessResult] = field(default_factory=list)
    errors: list[dict[str, Any]] = field(default_factory=list)


class PreprocessorService:
    """
    预处理服务类

    职责：
        1. PDF转图片（多页处理）
        2. 图片压缩（无损/视觉无损）
        3. 上传OSS/MinIO
    """

    def __init__(
        self,
        pdf_config: dict | None = None,
        image_config: dict | None = None,
        storage: Any = None,
    ):
        """
        初始化预处理服务

        Args:
            pdf_config: PDF转换配置字典
                - dpi: DPI 设置 (默认 300)
                - format: 输出格式 PNG/JPEG (默认 PNG)
                - quality: JPEG 质量 (默认 95)
                - timeout: 超时时间 (默认 60)
            image_config: 图片压缩配置字典
                - strategy: 压缩策略 (lossless/visually_lossless)
                - target_reduction_ratio: 目标压缩比例 (0.0-1.0)
                - resize_threshold: 缩小阈值 (0 表示不缩小)
                - resize_ratio: 缩小比例
                - quality: JPEG 质量 (默认 85)
            storage: 存储管理器实例（可选，默认使用全局storage_manager）
        """
        self.pdf_converter = PDFConverter(pdf_config or {})
        self.image_compressor = ImageCompressor(image_config or {})
        self.storage = storage or storage_manager

    def preprocess_file(
        self,
        file_bytes: bytes,
        filename: str,
        preprocess_type: PreprocessType = PreprocessType.AUTO,
        folder: str = "preprocessed",
    ) -> PreprocessResult:
        """
        预处理单个文件：PDF转图片/图片压缩 + 上传OSS

        Args:
            file_bytes: 文件二进制流
            filename: 原始文件名（用于判断类型和生成存储路径）
            preprocess_type: 预处理类型
            folder: 存储文件夹

        Returns:
            PreprocessResult(stored_path, metadata) 元组

        Raises:
            ValueError: 文件类型不支持或处理失败
        """
        original_size = len(file_bytes)
        original_filename = filename
        is_pdf = self._is_pdf(file_bytes, filename)

        # 判断预处理类型
        if preprocess_type == PreprocessType.AUTO:
            if is_pdf:
                actual_type = "pdf"
            else:
                actual_type = "image"
        elif preprocess_type == PreprocessType.PDF_ONLY:
            if not is_pdf:
                raise ValueError(f"PDF_ONLY 模式下文件不是PDF: {filename}")
            actual_type = "pdf"
        elif preprocess_type == PreprocessType.IMAGE_ONLY:
            if is_pdf:
                raise ValueError(f"IMAGE_ONLY 模式下文件是PDF: {filename}")
            actual_type = "image"
        else:
            actual_type = "image"

        try:
            if actual_type == "pdf":
                return self._process_pdf(file_bytes, filename, folder, original_size, original_filename)
            else:
                return self._process_image(file_bytes, filename, folder, original_size, original_filename)

        except Exception as e:
            logger.error(f"预处理文件失败: {filename}, error={e}", exc_info=True)
            raise ValueError(f"预处理文件失败: {e}") from e

    def _is_pdf(self, file_bytes: bytes, filename: str) -> bool:
        """判断是否为PDF文件"""
        if filename.lower().endswith(".pdf"):
            return True
        # 通过魔数判断
        if len(file_bytes) >= 4:
            return file_bytes[:4] == b"%PDF"
        return False

    def _process_pdf(
        self,
        file_bytes: bytes,
        filename: str,
        folder: str,
        original_size: int,
        original_filename: str,
    ) -> PreprocessResult:
        """处理PDF文件：转图片+压缩+上传"""
        # PDF转图片
        image_pages = self.pdf_converter.convert_pdf_to_images(file_bytes)
        page_count = len(image_pages)

        if page_count == 0:
            raise ValueError("PDF转换失败，无页面输出")

        logger.info(f"PDF转换成功，共{page_count}页: {original_filename}")

        # 生成唯一文件名前缀
        uuid_prefix = uuid.uuid4().hex
        base_name = original_filename.rsplit(".", 1)[0] if "." in original_filename else original_filename

        stored_paths = []
        total_processed_size = 0
        compression_strategy = "none"

        for page_idx, page_bytes in enumerate(image_pages):
            # 压缩图片
            compressed_bytes, strategy = self.image_compressor.compress_image(page_bytes)
            compression_strategy = strategy.value

            # 生成页码文件名
            page_filename = f"{base_name}_page_{page_idx + 1:04d}.jpg"

            # 上传到OSS
            stored_path = self.storage.upload_bytes(
                data=compressed_bytes,
                filename=page_filename,
                content_type="image/jpeg",
                folder=folder,
            )
            stored_paths.append(stored_path)
            total_processed_size += len(compressed_bytes)

            logger.debug(f"第{page_idx + 1}页上传成功: {stored_path}")

        # 返回主存储路径（第一页）和元数据
        metadata = PreprocessMetadata(
            original_size=original_size,
            processed_size=total_processed_size,
            page_count=page_count,
            compression_strategy=compression_strategy,
            preprocess_type="pdf",
            original_filename=original_filename,
        )

        return PreprocessResult(
            stored_path=",".join(stored_paths),  # 多页用逗号分隔
            metadata=metadata,
        )

    def _process_image(
        self,
        file_bytes: bytes,
        filename: str,
        folder: str,
        original_size: int,
        original_filename: str,
    ) -> PreprocessResult:
        """处理图片文件：压缩+上传"""
        # 压缩图片
        compressed_bytes, strategy = self.image_compressor.compress_image(file_bytes)

        # 上传到OSS
        stored_path = self.storage.upload_bytes(
            data=compressed_bytes,
            filename=filename,
            content_type=self._get_content_type(filename),
            folder=folder,
        )

        metadata = PreprocessMetadata(
            original_size=original_size,
            processed_size=len(compressed_bytes),
            page_count=1,
            compression_strategy=strategy.value,
            preprocess_type="image",
            original_filename=original_filename,
        )

        return PreprocessResult(
            stored_path=stored_path,
            metadata=metadata,
        )

    def _get_content_type(self, filename: str) -> str:
        """根据文件名获取Content-Type"""
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        content_types = {
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "png": "image/png",
            "gif": "image/gif",
            "webp": "image/webp",
            "bmp": "image/bmp",
            "tiff": "image/tiff",
        }
        return content_types.get(ext, "application/octet-stream")

    def execute_preprocess_task(
        self,
        files: list[dict[str, Any]],
        preprocess_type: PreprocessType = PreprocessType.AUTO,
        folder: str = "preprocessed",
    ) -> BatchPreprocessResult:
        """
        批量处理预处理任务

        Args:
            files: 文件列表，每个元素包含:
                - file_bytes: 文件二进制流
                - filename: 原始文件名
                - file_id: 文件ID（可选，用于返回结果关联）
            preprocess_type: 预处理类型
            folder: 存储文件夹

        Returns:
            BatchPreprocessResult: 包含成功/失败统计和结果列表
        """
        result = BatchPreprocessResult(total=len(files))

        for item in files:
            try:
                file_bytes = item["file_bytes"]
                filename = item["filename"]
                file_id = item.get("file_id", filename)

                preprocess_result = self.preprocess_file(
                    file_bytes=file_bytes,
                    filename=filename,
                    preprocess_type=preprocess_type,
                    folder=folder,
                )

                result.results.append(preprocess_result)
                result.success += 1
                logger.info(f"预处理成功: {filename} -> {preprocess_result.stored_path}")

            except Exception as e:
                result.failed += 1
                result.errors.append({
                    "file_id": item.get("file_id", item.get("filename", "unknown")),
                    "filename": item.get("filename", "unknown"),
                    "error": str(e),
                })
                logger.error(f"预处理失败: {item.get('filename', 'unknown')}, error={e}")

        logger.info(f"批量预处理完成: 总数={result.total}, 成功={result.success}, 失败={result.failed}")
        return result
