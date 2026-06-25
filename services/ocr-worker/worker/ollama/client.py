"""
Ollama 多模态模型客户端

调用 Ollama 的 Qwen2-VL 等多模态模型进行 OCR 识别
"""
import base64
import json
from typing import Any

import httpx

from worker.core.config import settings


class OCRError(Exception):
    """OCR 处理错误"""
    pass


class OCRTimeoutError(OCRError):
    """OCR 超时错误"""
    pass


class OllamaClient:
    """Ollama API 客户端"""

    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_MODEL
        self.timeout = settings.OCR_TIMEOUT

    def _read_image_as_base64(self, image_path: str) -> str:
        """从 MinIO 读取图片并转为 base64"""
        from minio import Minio

        minio_client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE,
        )

        response = minio_client.get_object(settings.MINIO_BUCKET, image_path)
        image_data = response.read()
        response.close()
        response.release_conn()

        return base64.b64encode(image_data).decode("utf-8")

    async def recognize(
        self,
        image_paths: list[str],
        system_prompt: str,
        user_prompt: str,
    ) -> dict[str, Any]:
        """
        调用 Ollama 进行 OCR 识别
        """
        # 读取图片并转为 base64
        images = []
        for path in image_paths:
            try:
                img_b64 = self._read_image_as_base64(path)
                images.append(img_b64)
            except Exception as e:
                raise OCRError(f"读取图片失败 {path}: {str(e)}")

        # 构建请求
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt, "images": images},
            ],
            "stream": False,
            "options": {"temperature": 0.1},
            # 让模型常驻显存，避免每个子任务都触发冷加载导致超时
            "keep_alive": "30m",
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=payload,
                )
                response.raise_for_status()
                result = response.json()
        except httpx.TimeoutException:
            raise OCRTimeoutError(f"Ollama 请求超时 ({self.timeout}s)")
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

            return {
                "fields": ocr_result.get("fields", []),
                "raw_json": ocr_result,
                "bboxes": ocr_result.get("bboxes", []),
            }
        except json.JSONDecodeError as e:
            raise OCRError(f"解析 OCR 结果失败: {str(e)}")


ollama_client = OllamaClient()
