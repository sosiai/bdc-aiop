"""
PDF转图片工具类

提供PDF文件转换为图片流的功能
"""
import io
import logging
from typing import List

logger = logging.getLogger(__name__)

PDF2IMAGE_AVAILABLE = False
try:
    from pdf2image import convert_from_bytes
    PDF2IMAGE_AVAILABLE = True
except ImportError:
    logger.warning("pdf2image 未安装，PDF转图片功能将不可用。请安装: pip install pdf2image")


class PDFConverter:
    """
    PDF转图片工具类

    职责：将PDF文件的所有页面转换为图片文件流
    """

    def __init__(self, config: dict | None = None):
        """
        初始化PDF转换器

        Args:
            config: PDF转图片配置字典
                - dpi: DPI 设置 (默认 300)
                - format: 输出格式 PNG/JPEG (默认 PNG)
                - quality: JPEG 质量 (默认 95)
                - timeout: 超时时间 (默认 60)
        """
        self.config = config or {}
        self.dpi = self.config.get("dpi", 300)
        self.format = self.config.get("format", "PNG").upper()
        self.quality = self.config.get("quality", 95)
        self.timeout = self.config.get("timeout", 60)

        if not PDF2IMAGE_AVAILABLE:
            logger.warning("pdf2image 未安装，PDF转换功能将不可用")

    def convert_pdf_to_images(self, pdf_bytes: bytes) -> List[bytes]:
        """
        将PDF转换为图片流列表

        Args:
            pdf_bytes: PDF文件二进制流

        Returns:
            图片二进制流列表，每个元素对应PDF的一页

        Raises:
            ImportError: pdf2image 未安装
        """
        if not PDF2IMAGE_AVAILABLE:
            raise ImportError("pdf2image 未安装，请运行: pip install pdf2image")

        try:
            from PIL import Image

            logger.info(f"开始转换PDF，DPI: {self.dpi}, 格式: {self.format}")

            images = convert_from_bytes(
                pdf_bytes,
                dpi=self.dpi,
                timeout=self.timeout
            )

            logger.info(f"PDF转换成功，共{len(images)}页")

            image_bytes_list = []
            for idx, img in enumerate(images):
                try:
                    output = io.BytesIO()

                    if self.format == "JPEG":
                        if img.mode in ("RGBA", "LA", "P"):
                            background = Image.new("RGB", img.size, (255, 255, 255))
                            if img.mode == "P":
                                img = img.convert("RGBA")
                            background.paste(img, mask=img.split()[-1] if img.mode in ("RGBA", "LA") else None)
                            img = background
                        img.save(output, format="JPEG", quality=self.quality)
                    else:
                        img.save(output, format="PNG")

                    image_bytes = output.getvalue()
                    image_bytes_list.append(image_bytes)
                    logger.debug(f"第{idx + 1}页转换完成，大小: {len(image_bytes)} bytes")

                except Exception as e:
                    logger.warning(f"第{idx + 1}页转换失败: {e}，跳过该页")
                    continue

            logger.info(f"PDF转换完成，成功转换{len(image_bytes_list)}页")
            return image_bytes_list

        except Exception as e:
            logger.error(f"PDF转换失败: {e}", exc_info=True)
            raise

    def get_pdf_page_count(self, pdf_bytes: bytes) -> int:
        """
        获取PDF页数

        Args:
            pdf_bytes: PDF文件二进制流

        Returns:
            PDF总页数

        Raises:
            ImportError: pdf2image 未安装
        """
        if not PDF2IMAGE_AVAILABLE:
            raise ImportError("pdf2image 未安装，请运行: pip install pdf2image")

        try:
            from pdf2image import pdfinfo_from_bytes

            info = pdfinfo_from_bytes(pdf_bytes)
            page_count = info.get("Pages", 0)
            logger.debug(f"PDF总页数: {page_count}")
            return page_count

        except Exception as e:
            logger.error(f"获取PDF页数失败: {e}", exc_info=True)
            raise
