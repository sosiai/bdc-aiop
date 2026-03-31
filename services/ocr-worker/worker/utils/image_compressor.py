"""
图片压缩工具类

提供图片无损或视觉无损压缩功能
"""
import io
import logging
from enum import Enum
from typing import List, Tuple

logger = logging.getLogger(__name__)

# 常见图片格式魔数（用于快速校验，避免 PIL 尝试解析 HTML 等非图片内容）
_IMAGE_MAGIC = {
    b"\xff\xd8\xff": "JPEG",
    b"\x89PNG\r\n\x1a\n": "PNG",
    b"GIF87a": "GIF",
    b"GIF89a": "GIF",
    b"BM": "BMP",
    b"\x49\x49\x2a\x00": "TIFF",
    b"\x4d\x4d\x00\x2a": "TIFF",
    b"RIFF": "WebP",
}


def _is_valid_image_bytes(data: bytes) -> bool:
    """根据魔数判断是否为支持的图片格式。"""
    if not data or len(data) < 3:
        return False
    for magic, _ in _IMAGE_MAGIC.items():
        if data.startswith(magic):
            if magic == b"RIFF" and len(data) >= 12:
                if data[8:12] != b"WEBP":
                    return False
            return True
    return False


class CompressionStrategy(Enum):
    """压缩策略枚举"""
    LOSSLESS = "lossless"
    VISUALLY_LOSSLESS = "visually_lossless"


class ImageCompressor:
    """
    图片压缩工具类

    职责：提供图片流压缩功能，优先无损压缩，不足时使用视觉无损压缩
    """

    def __init__(self, config: dict | None = None):
        """
        初始化图片压缩器

        Args:
            config: 图片压缩配置字典
                - strategy: 压缩策略 (lossless/visually_lossless)
                - target_reduction_ratio: 目标压缩比例 (0.0-1.0)
                - lossless_threshold: 无损压缩阈值
                - resize_threshold: 缩小阈值 (0 表示不缩小)
                - resize_ratio: 缩小比例
                - quality: JPEG 质量 (默认 85)
                - optimize: 优化标志 (默认 True)
                - progressive: 渐进式编码 (默认 True)
        """
        self.config = config or {}
        self.strategy = self.config.get("strategy", "lossless")
        self.target_reduction = self.config.get("target_reduction_ratio", 0.5)
        self.lossless_threshold = self.config.get("lossless_threshold", 0.5)
        self.resize_threshold = self.config.get("resize_threshold", 0)
        self.resize_ratio = self.config.get("resize_ratio", 0.5)
        self.quality = self.config.get("quality", 85)
        self.optimize = self.config.get("optimize", True)
        self.progressive = self.config.get("progressive", True)

    def compress_image(self, image_bytes: bytes) -> Tuple[bytes, CompressionStrategy]:
        """
        压缩图片

        Args:
            image_bytes: 原始图片二进制流

        Returns:
            (compressed_bytes, strategy) 元组

        Raises:
            ValueError: 内容非支持的图片格式
        """
        try:
            from PIL import Image
        except ImportError:
            logger.warning("PIL/Pillow 未安装，返回原始图片")
            return image_bytes, CompressionStrategy.LOSSLESS

        if not _is_valid_image_bytes(image_bytes):
            raise ValueError("内容非支持的图片格式，可能为 HTML 或错误页面")

        try:
            original_size = len(image_bytes)

            # 高分辨率缩小
            image_bytes = self._maybe_resize(image_bytes)

            # 优先尝试无损压缩
            compressed_bytes, reduction_ratio = self._lossless_compress(image_bytes)

            if reduction_ratio >= self.target_reduction:
                logger.info(f"无损压缩成功，压缩比例: {reduction_ratio:.2%}")
                return compressed_bytes, CompressionStrategy.LOSSLESS

            # 无损压缩不足，尝试视觉无损压缩
            visually_compressed = self._visually_lossless_compress(image_bytes)
            visually_size = len(visually_compressed)
            visually_reduction = 1 - (visually_size / original_size) if original_size > 0 else 0

            if visually_reduction >= self.target_reduction:
                logger.info(f"视觉无损压缩成功，压缩比例: {visually_reduction:.2%}")
            else:
                logger.warning(f"视觉无损压缩仍不足({visually_reduction:.2%})，返回视觉无损压缩结果")

            return visually_compressed, CompressionStrategy.VISUALLY_LOSSLESS

        except ValueError:
            raise
        except Exception as e:
            logger.warning("图片压缩失败，跳过上传: %s", e)
            raise

    def _maybe_resize(self, image_bytes: bytes) -> bytes:
        """
        当图片宽或高超过 resize_threshold 时，按 resize_ratio 缩小。
        """
        try:
            from PIL import Image
        except ImportError:
            return image_bytes

        if not self.resize_threshold or self.resize_ratio <= 0:
            return image_bytes

        try:
            img = Image.open(io.BytesIO(image_bytes))
            w, h = img.size
            if w <= self.resize_threshold and h <= self.resize_threshold:
                return image_bytes

            new_w = max(1, int(w * self.resize_ratio))
            new_h = max(1, int(h * self.resize_ratio))

            if new_w > self.resize_threshold or new_h > self.resize_threshold:
                scale = min(self.resize_threshold / w, self.resize_threshold / h)
                new_w = max(1, int(w * scale))
                new_h = max(1, int(h * scale))

            resized = img.resize((new_w, new_h), Image.LANCZOS)
            out = io.BytesIO()
            fmt = img.format or "PNG"

            if fmt.upper() in ("JPEG", "JPG"):
                if resized.mode in ("RGBA", "LA", "P"):
                    resized = resized.convert("RGB")
                resized.save(out, format="JPEG", quality=95, optimize=True)
            else:
                resized.save(out, format=fmt or "PNG", optimize=True)

            logger.info("高分辨率缩小 %dx%d -> %dx%d (阈值=%s 比例=%s)", w, h, new_w, new_h, self.resize_threshold, self.resize_ratio)
            return out.getvalue()
        except Exception as e:
            logger.warning("图片缩小失败，使用原图: %s", e)
            return image_bytes

    def _lossless_compress(self, image_bytes: bytes) -> Tuple[bytes, float]:
        """无损压缩"""
        try:
            from PIL import Image
        except ImportError:
            return image_bytes, 0.0

        try:
            original_size = len(image_bytes)
            img = Image.open(io.BytesIO(image_bytes))
            output = io.BytesIO()

            if img.format == "PNG":
                img.save(output, format="PNG", optimize=True)
            elif img.format == "JPEG":
                img.save(output, format="JPEG", optimize=True, quality=100)
            else:
                if img.mode in ("RGBA", "LA"):
                    img.save(output, format="PNG", optimize=True)
                else:
                    img.save(output, format="PNG", optimize=True)

            compressed_bytes = output.getvalue()
            compressed_size = len(compressed_bytes)
            reduction_ratio = 1 - (compressed_size / original_size) if original_size > 0 else 0.0
            return compressed_bytes, reduction_ratio

        except Exception as e:
            logger.warning("无损压缩失败(内容可能非有效图片): %s", e)
            raise

    def _visually_lossless_compress(self, image_bytes: bytes) -> bytes:
        """视觉无损压缩"""
        try:
            from PIL import Image
        except ImportError:
            return image_bytes

        try:
            img = Image.open(io.BytesIO(image_bytes))

            if img.mode in ("RGBA", "LA", "P"):
                background = Image.new("RGB", img.size, (255, 255, 255))
                if img.mode == "P":
                    img = img.convert("RGBA")
                background.paste(img, mask=img.split()[-1] if img.mode in ("RGBA", "LA") else None)
                img = background

            output = io.BytesIO()
            img.save(output, format="JPEG", quality=self.quality, optimize=self.optimize, progressive=self.progressive)
            return output.getvalue()

        except Exception as e:
            logger.warning("视觉无损压缩失败(内容可能非有效图片): %s", e)
            raise
