"""
OCR 客户端工厂

根据 model_provider 返回对应的 OCR 客户端
"""
import json
import logging
from typing import Any, Protocol

from worker.core.config import settings

logger = logging.getLogger(__name__)


class OCRClient(Protocol):
    """OCR 客户端协议"""

    async def recognize(
        self,
        image_paths: list[str],
        system_prompt: str,
        user_prompt: str,
        model_name: str,
    ) -> dict[str, Any]:
        """执行 OCR 识别"""
        ...


class OllamaOCRClient:
    """Ollama OCR 客户端 (本地调试模型)"""

    async def recognize(
        self,
        image_paths: list[str],
        system_prompt: str,
        user_prompt: str,
        model_name: str = "qwen2-vl",
    ) -> dict[str, Any]:
        """调用 Ollama API 进行 OCR"""
        import base64
        import json

        import httpx
        from minio import Minio

        # 读取图片并转为 base64
        images = []
        for path in image_paths:
            try:
                minio_client = Minio(
                    settings.MINIO_ENDPOINT,
                    access_key=settings.MINIO_ACCESS_KEY,
                    secret_key=settings.MINIO_SECRET_KEY,
                    secure=settings.MINIO_SECURE,
                )
                response = minio_client.get_object(settings.MINIO_BUCKET, path)
                image_data = response.read()
                response.close()
                response.release_conn()
                images.append(base64.b64encode(image_data).decode("utf-8"))
            except Exception as e:
                raise OCRError(f"读取图片失败 {path}: {str(e)}")

        # 构建请求
        payload = {
            "model": model_name,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt, "images": images},
            ],
            "stream": False,
            "options": {"temperature": 0.1},
        }

        logger.info(f"Ollama 请求: model={model_name}, base_url={settings.OLLAMA_BASE_URL}, 图片数量={len(images)}")

        try:
            async with httpx.AsyncClient(timeout=settings.OCR_TIMEOUT) as client:
                response = await client.post(
                    f"{settings.OLLAMA_BASE_URL}/api/chat",
                    json=payload,
                )
                logger.info(f"Ollama 响应状态: {response.status_code}")
                if response.status_code != 200:
                    logger.error(f"Ollama 错误响应: {response.text[:500]}")
                response.raise_for_status()
                result = response.json()
        except httpx.TimeoutException:
            raise OCRTimeoutError(f"Ollama 请求超时 ({settings.OCR_TIMEOUT}s)")
        except httpx.HTTPError as e:
            raise OCRError(f"Ollama 请求失败: {str(e)}")

        return self._parse_response(result)

    def _parse_response(self, response: dict) -> dict[str, Any]:
        """解析 Ollama 响应"""
        try:
            content = response.get("message", {}).get("content", "")

            # 清理 markdown 格式
            if content.startswith("```json"):
                content = content[7:]
            elif content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()

            ocr_result = json.loads(content)

            # glm-ocr 返回的是简单键值对格式 {"字段名": "值"}
            # 需要转换为 fields 格式
            if "fields" not in ocr_result:
                fields = []
                for key, value in ocr_result.items():
                    if isinstance(value, str):
                        fields.append({
                            "field_name": key,
                            "field_value": value,
                            "confidence": None,
                        })
                return {
                    "fields": fields,
                    "raw_json": ocr_result,
                    "bboxes": [],
                }

            return {
                "fields": ocr_result.get("fields", []),
                "raw_json": ocr_result,
                "bboxes": ocr_result.get("bboxes", []),
            }
        except json.JSONDecodeError as e:
            raise OCRError(f"解析 OCR 结果失败: {str(e)}")


class InternalOCRClient:
    """院内 OCR 客户端 (HTTP 接口)"""

    def __init__(self):
        self.endpoint = settings.INTERNAL_OCR_ENDPOINT
        self.timeout = settings.OCR_TIMEOUT

    async def recognize(
        self,
        image_paths: list[str],
        system_prompt: str,
        user_prompt: str,
        model_name: str = "internal-ocr-v1",
    ) -> dict[str, Any]:
        """调用院内 OCR HTTP 接口"""
        import base64
        import json

        import httpx
        from minio import Minio

        # 读取图片并转为 base64
        images = []
        for path in image_paths:
            try:
                minio_client = Minio(
                    settings.MINIO_ENDPOINT,
                    access_key=settings.MINIO_ACCESS_KEY,
                    secret_key=settings.MINIO_SECRET_KEY,
                    secure=settings.MINIO_SECURE,
                )
                response = minio_client.get_object(settings.MINIO_BUCKET, path)
                image_data = response.read()
                response.close()
                response.release_conn()
                images.append(base64.b64encode(image_data).decode("utf-8"))
            except Exception as e:
                raise OCRError(f"读取图片失败 {path}: {str(e)}")

        # 构建请求
        payload = {
            "model": model_name,
            "images": images,
            "prompt": user_prompt,
            "system_prompt": system_prompt,
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    self.endpoint,
                    json=payload,
                )
                response.raise_for_status()
                result = response.json()
        except httpx.TimeoutException:
            raise OCRTimeoutError(f"院内 OCR 请求超时 ({self.timeout}s)")
        except httpx.HTTPError as e:
            raise OCRError(f"院内 OCR 请求失败: {str(e)}")

        return self._parse_response(result)

    def _parse_response(self, response: dict) -> dict[str, Any]:
        """解析院内 OCR 响应"""
        try:
            # 假设院内 OCR 返回格式: { "results": [...], "bboxes": [...] }
            results = response.get("results", [])
            bboxes = response.get("bboxes", [])

            # 转换为统一格式
            fields = []
            for i, r in enumerate(results):
                fields.append({
                    "field_name": r.get("field_name", f"field_{i}"),
                    "field_value": r.get("field_value", ""),
                    "confidence": r.get("confidence", 0.0),
                })

            return {
                "fields": fields,
                "raw_json": response,
                "bboxes": bboxes,
            }
        except Exception as e:
            raise OCRError(f"解析院内 OCR 结果失败: {str(e)}")


class OCRError(Exception):
    """OCR 处理错误"""
    pass


class OCRTimeoutError(OCRError):
    """OCR 超时错误"""
    pass


def get_ocr_client(provider: str):
    """
    根据 provider 获取对应的 OCR 客户端

    Args:
        provider: "internal" | "ollama" | "custom"

    Returns:
        对应的 OCR 客户端实例
    """
    if provider == "internal":
        logger.info("使用院内 OCR 客户端")
        return InternalOCRClient()
    elif provider == "ollama":
        logger.info("使用 Ollama OCR 客户端")
        return OllamaOCRClient()
    else:
        # 默认使用 Ollama
        logger.warning(f"未知的 provider: {provider}，默认使用 Ollama")
        return OllamaOCRClient()
