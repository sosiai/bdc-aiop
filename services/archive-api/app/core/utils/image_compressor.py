"""
图片压缩工具类

提供图片预处理功能：
1. EXIF 方向自动旋正
2. 清晰度增强（对比度、锐化、反锐化掩模）
3. 高分辨率缩小
4. 无损/视觉无损压缩

参考 V1.7 image_compressor.py 实现
"""

import io
import logging
from enum import Enum
from typing import Tuple, Optional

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
    NONE = "none"


class ImageCompressor:
    """
    图片压缩工具类

    职责：提供图片流压缩功能，支持：
    1. EXIF 方向自动旋正
    2. 清晰度增强
    3. 高分辨率缩小
    4. 优先无损压缩，不足时视觉无损
    """

    def __init__(self, config: dict | None = None):
        """
        初始化图片压缩器

        Args:
            config: 图片压缩配置字典
                - strategy: 压缩策略 (lossless/visually_lossless)
                - target_reduction_ratio: 目标压缩比例 (0.0-1.0)
                - resize_threshold: 缩小阈值 (0 表示不缩小)
                - resize_ratio: 缩小比例
                - quality: JPEG 质量 (默认 85)
                - optimize: 优化标志 (默认 True)
                - progressive: 渐进式编码 (默认 True)
                - clarity_enhancement: 清晰度增强配置
                    - enabled: 是否启用 (默认 False)
                    - contrast_factor: 对比度因子 (默认 1.15)
                    - sharpness_factor: 锐化因子 (默认 1.4)
                    - unsharp_radius: 反锐化半径 (默认 1.5)
                    - unsharp_percent: 反锐化百分比 (默认 130)
                    - unsharp_threshold: 反锐化阈值 (默认 3)
                - clarity_auto_trigger: 自动触发策略
                    - force_apply: 强制应用 (默认 False)
                    - min_width: 最小宽度阈值 (默认 1200)
                    - min_height: 最小高度阈值 (默认 1200)
                    - edge_variance_threshold: 边缘方差阈值 (默认 180.0)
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

        # 清晰度增强配置
        self.clarity_enhancement = self._get_nested_config("clarity_enhancement")
        self.clarity_auto_trigger = self._get_nested_config("clarity_auto_trigger")

        self.enable_detail_log = self.config.get("enable_detail_log", False)

    def _get_nested_config(self, key: str) -> dict:
        """安全获取嵌套配置"""
        value = self.config.get(key)
        return value if isinstance(value, dict) else {}

    def compress_image(self, image_bytes: bytes) -> Tuple[bytes, CompressionStrategy]:
        """
        压缩图片

        处理流程：
        1. EXIF 方向旋正
        2. 清晰度增强（可选）
        3. 高分辨率缩小（可选）
        4. 无损压缩 → 视觉无损压缩（按需）

        Args:
            image_bytes: 原始图片二进制流

        Returns:
            (compressed_bytes, strategy) 元组

        Raises:
            ValueError: 内容非支持的图片格式
        """
        try:
            from PIL import Image, ImageOps, ImageEnhance, ImageFilter
        except ImportError:
            logger.warning("PIL/Pillow 未安装，返回原始图片")
            return image_bytes, CompressionStrategy.NONE

        if not _is_valid_image_bytes(image_bytes):
            raise ValueError("内容非支持的图片格式，可能为 HTML 或错误页面")

        try:
            original_size = len(image_bytes)
            original_width, original_height = self._safe_get_image_size(image_bytes)

            # 方向预处理：按 EXIF 方向标记自动旋正，避免横图/倒立图
            image_bytes = self._normalize_image_orientation(image_bytes)

            # 清晰度增强：在压缩前做轻量锐化/对比度增强
            image_bytes = self._enhance_clarity(image_bytes)

            # 高分辨率缩小
            image_bytes = self._maybe_resize(image_bytes)

            pre_compress_size = len(image_bytes)

            # 优先尝试无损压缩
            compressed_bytes, reduction_ratio = self._lossless_compress(image_bytes)

            if reduction_ratio >= self.target_reduction:
                if self.enable_detail_log:
                    logger.info(
                        "图片处理完成(无损): 原始=%dB(%sx%s), 预处理后=%dB, 输出=%dB, 目标压缩率=%.2f%%, 实际压缩率=%.2f%%",
                        original_size, original_width, original_height, pre_compress_size, len(compressed_bytes),
                        self.target_reduction * 100, reduction_ratio * 100
                    )
                return compressed_bytes, CompressionStrategy.LOSSLESS

            # 无损压缩不足，尝试视觉无损压缩
            visually_compressed = self._visually_lossless_compress(image_bytes)
            visually_size = len(visually_compressed)
            visually_reduction = 1 - (visually_size / original_size) if original_size > 0 else 0

            if visually_reduction >= self.target_reduction:
                if self.enable_detail_log:
                    logger.info(
                        "图片处理完成(视觉无损): 原始=%dB(%sx%s), 预处理后=%dB, 输出=%dB, 目标压缩率=%.2f%%, 实际压缩率=%.2f%%",
                        original_size, original_width, original_height, pre_compress_size, len(visually_compressed),
                        self.target_reduction * 100, visually_reduction * 100
                    )
                return visually_compressed, CompressionStrategy.VISUALLY_LOSSLESS
            else:
                logger.warning(f"视觉无损压缩仍不足({visually_reduction:.2%})，返回视觉无损压缩结果")
                return visually_compressed, CompressionStrategy.VISUALLY_LOSSLESS

        except ValueError:
            raise
        except Exception as e:
            logger.warning("图片压缩失败，跳过上传: %s", e)
            raise

    def _normalize_image_orientation(self, image_bytes: bytes) -> bytes:
        """
        根据 EXIF Orientation 自动旋转图片为正向。

        典型场景：手机拍照图片像素未旋转、仅靠 EXIF 标记方向。
        """
        try:
            from PIL import Image, ImageOps
        except ImportError:
            return image_bytes

        try:
            img = Image.open(io.BytesIO(image_bytes))
            source_format = img.format or "PNG"
            fixed_img = ImageOps.exif_transpose(img)

            if fixed_img is img:
                return image_bytes

            output = io.BytesIO()
            fmt = source_format
            if fmt.upper() in ("JPEG", "JPG"):
                if fixed_img.mode in ("RGBA", "LA", "P"):
                    fixed_img = fixed_img.convert("RGB")
                fixed_img.save(output, format="JPEG", quality=95, optimize=True)
            else:
                fixed_img.save(output, format=fmt, optimize=True)

            logger.info("已按 EXIF 方向自动旋正图片")
            return output.getvalue()
        except Exception as e:
            logger.warning("图片方向预处理失败，使用原图: %s", e)
            return image_bytes

    def _enhance_clarity(self, image_bytes: bytes) -> bytes:
        """
        图片清晰度增强（可配置，默认关闭）。

        用于缓解轻度模糊、低对比度导致的 OCR 误识别。
        """
        try:
            from PIL import Image, ImageEnhance, ImageFilter
        except ImportError:
            return image_bytes

        if not self.clarity_enhancement.get("enabled", False):
            return image_bytes

        try:
            img = Image.open(io.BytesIO(image_bytes))
            source_format = img.format or "PNG"

            should_apply, reason, score = self._should_apply_clarity_enhancement(img)
            if not should_apply:
                if self.enable_detail_log:
                    logger.info(
                        "跳过清晰度增强: 原因=%s, 分辨率=%dx%d, 清晰度分数=%.2f",
                        reason, img.size[0], img.size[1], score
                    )
                return image_bytes

            # 可选：先做轻度放大，提升小字号文字可辨识度
            upscale = float(self.clarity_enhancement.get("upscale_factor", 1.0))
            if upscale > 1.0:
                w, h = img.size
                img = img.resize(
                    (max(1, int(w * upscale)), max(1, int(h * upscale))),
                    Image.LANCZOS,
                )

            contrast_factor = float(self.clarity_enhancement.get("contrast_factor", 1.15))
            sharpness_factor = float(self.clarity_enhancement.get("sharpness_factor", 1.4))
            unsharp_radius = float(self.clarity_enhancement.get("unsharp_radius", 1.5))
            unsharp_percent = int(self.clarity_enhancement.get("unsharp_percent", 130))
            unsharp_threshold = int(self.clarity_enhancement.get("unsharp_threshold", 3))

            # 先提对比，再锐化 + 反锐化掩模
            img = ImageEnhance.Contrast(img).enhance(contrast_factor)
            img = ImageEnhance.Sharpness(img).enhance(sharpness_factor)
            img = img.filter(
                ImageFilter.UnsharpMask(
                    radius=unsharp_radius,
                    percent=unsharp_percent,
                    threshold=unsharp_threshold,
                )
            )

            output = io.BytesIO()
            fmt = source_format
            if fmt.upper() in ("JPEG", "JPG"):
                if img.mode in ("RGBA", "LA", "P"):
                    img = img.convert("RGB")
                img.save(output, format="JPEG", quality=95, optimize=True)
            else:
                img.save(output, format=fmt, optimize=True)

            enhanced_bytes = output.getvalue()
            if self.enable_detail_log:
                logger.info(
                    "已执行图片清晰度增强: 原因=%s, 清晰度分数=%.2f, 输入=%dB, 输出=%dB",
                    reason, score, len(image_bytes), len(enhanced_bytes)
                )
            else:
                logger.info("已执行图片清晰度增强: %s", reason)
            return enhanced_bytes

        except Exception as e:
            logger.warning("图片清晰度增强失败，使用原图: %s", e)
            return image_bytes

    def _should_apply_clarity_enhancement(self, img: "Image.Image") -> Tuple[bool, str, float]:
        """
        自动触发策略：
        - force_apply=true：总是增强
        - 否则仅当图片较小或清晰度分数偏低时增强
        """
        try:
            from PIL import ImageFilter
            from PIL.ImageStat import Stat
        except ImportError:
            return False, "pil_missing", 0.0

        if not self.clarity_auto_trigger:
            score = self._estimate_edge_variance(img)
            return True, "auto_trigger_not_configured", score

        if bool(self.clarity_auto_trigger.get("force_apply", False)):
            score = self._estimate_edge_variance(img)
            return True, "force_apply", score

        min_width = int(self.clarity_auto_trigger.get("min_width", 1200))
        min_height = int(self.clarity_auto_trigger.get("min_height", 1200))
        edge_var_threshold = float(self.clarity_auto_trigger.get("edge_variance_threshold", 180.0))

        w, h = img.size
        if w < min_width or h < min_height:
            score = self._estimate_edge_variance(img)
            return True, f"low_resolution({w}x{h})", score

        score = self._estimate_edge_variance(img)
        if score < edge_var_threshold:
            return True, f"low_edge_variance({score:.2f}<{edge_var_threshold:.2f})", score

        return False, "quality_ok", score

    def _estimate_edge_variance(self, img: "Image.Image") -> float:
        """
        用边缘图方差粗略估计清晰度（值越大通常越清晰）。
        """
        try:
            from PIL import ImageFilter, ImageStat
        except ImportError:
            return 0.0

        try:
            gray = img.convert("L")
            edge = gray.filter(ImageFilter.FIND_EDGES)
            stat = ImageStat.Stat(edge)
            return float(stat.var[0]) if stat.var else 0.0
        except Exception:
            return 0.0

    def _safe_get_image_size(self, image_bytes: bytes) -> Tuple[int, int]:
        """安全获取图片宽高，失败返回(0, 0)。"""
        try:
            from PIL import Image
        except ImportError:
            return 0, 0

        try:
            img = Image.open(io.BytesIO(image_bytes))
            return img.size
        except Exception:
            return 0, 0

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
            source_format = img.format or "PNG"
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
                img.save(output, format="JPEG", quality=100, optimize=True)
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
            img.save(
                output,
                format="JPEG",
                quality=self.quality,
                optimize=self.optimize,
                progressive=self.progressive
            )
            return output.getvalue()

        except Exception as e:
            logger.warning("视觉无损压缩失败(内容可能非有效图片): %s", e)
            raise