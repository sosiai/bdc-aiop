"""
OCR 客户端工厂

根据 model_provider 返回对应的 OCR 客户端
"""
import base64
from datetime import datetime
import hashlib
import hmac
import json
import logging
import random
import re
import time
import urllib.parse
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


# OCR 字段英文到中文映射
OCR_FIELD_MAPPING = {
    "registration_time": "登记时间",
    "property_cert_no": "不动产权证书号",
    "house_owner": "房屋所有权人",
}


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
            "keep_alive": "30m",  # 防止模型在分片请求间被卸载，减少重复加载开销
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

            # 尝试解析为 JSON
            try:
                ocr_result = json.loads(content)

                # glm-ocr 返回的是简单键值对格式 {"字段名": "值"}
                # 需要转换为 fields 格式
                # 英文 key 映射为中文显示
                if "fields" not in ocr_result:
                    fields = []
                    for key, value in ocr_result.items():
                        if isinstance(value, str):
                            # 将英文 key 映射为中文显示
                            display_key = OCR_FIELD_MAPPING.get(key, key)
                            fields.append({
                                "field_name": display_key,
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
            except json.JSONDecodeError:
                # glm-ocr 返回纯文本，解析 user_prompt 提取目标字段
                target_fields = self._parse_fields_from_prompt(
                    response.get("prompt", {}).split("system", 1)[-1] if "prompt" in response else ""
                )

                # 文本作为整体返回
                fields = []
                if target_fields:
                    # 尝试从文本中匹配目标字段
                    for target in target_fields:
                        fields.append({
                            "field_name": target,
                            "field_value": content,
                            "confidence": None,
                        })
                else:
                    fields.append({
                        "field_name": "text",
                        "field_value": content,
                        "confidence": None,
                    })

                return {
                    "fields": fields,
                    "raw_json": {"text": content},
                    "bboxes": [],
                }
        except Exception as e:
            raise OCRError(f"解析 OCR 结果失败: {str(e)}")

    def _parse_fields_from_prompt(self, prompt: str) -> list[str]:
        """从 prompt 解析目标字段名"""
        import re
        fields = []
        # 匹配 "- 字段名：说明" 格式
        pattern = r'- (\S+)：'
        matches = re.findall(pattern, prompt)
        return matches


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


class PaddleOCRClient:
    """PaddleOCR 客户端 (本地运行，支持检测+识别，返回真实 bbox)

    使用子进程运行以避免 PaddlePaddle 全局状态冲突问题。
    """

    _subprocess = None  # 子进程

    def __init__(self):
        self.timeout = settings.OCR_TIMEOUT

    async def recognize(
        self,
        image_paths: list[str],
        system_prompt: str,
        user_prompt: str,
        model_name: str = "pp-ocrv4",
    ) -> dict[str, Any]:
        """
        调用 PaddleOCR 进行识别（检测+识别一体化）

        使用子进程执行 OCR 以避免 PaddlePaddle 全局状态冲突。
        """
        import re
        import json
        import os
        import tempfile
        import asyncio
        from minio import Minio

        all_results = []

        for image_path in image_paths:
            try:
                # 从 MinIO 下载图片到临时文件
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

                # 保存到临时文件
                with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
                    tmp.write(image_data)
                    tmp_path = tmp.name

                try:
                    # 调用 PaddleOCR Python 脚本
                    result = await self._run_paddleocr_subprocess(tmp_path)
                    if result:
                        all_results.extend(result)
                finally:
                    os.unlink(tmp_path)

            except Exception as e:
                logger.error(f"PaddleOCR 处理图片失败 {image_path}: {e}")

        # 解析 user_prompt 提取目标字段
        target_fields = self._parse_fields_from_prompt(user_prompt)

        # 根据 target_fields 匹配字段
        fields = self._match_fields(all_results, target_fields, user_prompt)

        return {
            "fields": fields,
            "raw_json": {
                "fields": fields,
                "all_detections": all_results,
                "bboxes": [r["bbox"] for r in all_results],
            },
            "bboxes": [r["bbox"] for r in all_results],
        }

    async def _run_paddleocr_subprocess(self, image_path: str) -> list[dict]:
        """在子进程中运行 PaddleOCR"""
        import asyncio
        import os
        import sys
        import tempfile

        # 构建脚本内容
        script_content = f'''import os
os.environ["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] = "True"
os.environ["FLAGS_enable_pir_api"] = "0"
os.environ["FLAGS_enable_pir_in_executor"] = "0"
import sys
import json
from paddleocr import PaddleOCR

ocr = PaddleOCR(lang="ch")
img_path = sys.argv[1]
result = ocr.ocr(img_path)

outputs = []
if result and result[0]:
    for line in result[0]:
        bbox = line[0]
        text = line[1][0]
        confidence = line[1][1]
        xs = [p[0] for p in bbox]
        ys = [p[1] for p in bbox]
        x_min, x_max = min(xs), max(xs)
        y_min, y_max = min(ys), max(ys)
        outputs.append({{
            "text": text,
            "confidence": float(confidence),
            "bbox": {{
                "x": float(x_min),
                "y": float(y_min),
                "width": float(x_max - x_min),
                "height": float(y_max - y_min),
                "page": 1
            }}
        }})

print(json.dumps(outputs))
'''

        try:
            # 写入临时脚本文件
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(script_content)
                script_path = f.name

            try:
                proc = await asyncio.create_subprocess_exec(
                    sys.executable, script_path, image_path,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=self.timeout)
            finally:
                os.unlink(script_path)

            if proc.returncode != 0:
                logger.error(f"PaddleOCR 子进程失败: {stderr.decode()}")
                return []

            result_json = json.loads(stdout.decode())
            return result_json
        except asyncio.TimeoutError:
            logger.error(f"PaddleOCR 子进程超时 ({self.timeout}s)")
            raise OCRTimeoutError(f"PaddleOCR 执行超时 ({self.timeout}s)")
        except Exception as e:
            logger.error(f"PaddleOCR 子进程异常: {e}")
            return []

    def _parse_fields_from_prompt(self, user_prompt: str) -> list[dict]:
        """从 user_prompt 解析目标字段"""
        fields = []
        # 匹配 "字段名：说明" 格式
        pattern = r'- (\S+)：(.+)'
        matches = re.findall(pattern, user_prompt)
        for match in matches:
            field_name, description = match
            fields.append({
                "name": field_name,
                "description": description,
            })
        return fields

    def _match_fields(self, detections: list[dict], target_fields: list[dict], user_prompt: str) -> list[dict]:
        """根据检测结果匹配目标字段"""
        fields = []

        if not target_fields:
            for det in detections:
                fields.append({
                    "field_name": f"text_{len(fields)}",
                    "field_value": det["text"],
                    "confidence": det["confidence"],
                    "bbox": det["bbox"],
                })
            return fields

        for target in target_fields:
            field_name = target["name"]
            description = target["description"]
            best_match = None
            best_score = 0

            for det in detections:
                text = det["text"].lower()
                desc_lower = description.lower()

                score = 0
                desc_keywords = re.split(r'[，。、,\s]+', desc_lower)
                for kw in desc_keywords:
                    if kw and len(kw) > 1 and kw in text:
                        score += len(kw)

                if score > best_score:
                    best_score = score
                    best_match = det

            if best_match and best_score > 0:
                fields.append({
                    "field_name": field_name,
                    "field_value": best_match["text"],
                    "confidence": best_match["confidence"],
                    "bbox": best_match["bbox"],
                })
            else:
                fields.append({
                    "field_name": field_name,
                    "field_value": "",
                    "confidence": 0.0,
                    "bbox": None,
                })

        return fields


class HTTPOCRClient:
    """HTTP OCR 客户端 (调用外部 OCR HTTP 服务)"""

    def __init__(self, api_url: str = "http://localhost:8860/ocr"):
        self.api_url = api_url
        self.timeout = settings.OCR_TIMEOUT

    async def recognize(
        self,
        image_paths: list[str],
        system_prompt: str,
        user_prompt: str,
        model_name: str = "http-ocr",
    ) -> dict[str, Any]:
        """
        调用 HTTP OCR 服务 (PaddleOCR Server)

        Args:
            image_paths: MinIO 文件路径列表
            system_prompt: 系统提示
            user_prompt: 用户提示（包含要提取的字段说明）
            model_name: 模型名称

        Returns:
            统一格式的 OCR 结果，包含真实 bbox 坐标
        """
        import re
        import httpx
        from minio import Minio

        # 解析 user_prompt 提取目标字段
        target_fields = self._parse_fields_from_prompt(user_prompt)

        all_results = []

        for image_path in image_paths:
            try:
                # 从 MinIO 下载图片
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

                # 调用 HTTP OCR 服务
                files = {"file": (image_path, image_data, "image/jpeg")}
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    resp = await client.post(self.api_url, files=files)
                    resp.raise_for_status()
                    result = resp.json()

                if result.get("success") and result.get("results"):
                    for r in result["results"]:
                        all_results.append({
                            "text": r.get("text", ""),
                            "confidence": r.get("confidence", 0.0),
                            "bbox": r.get("bbox", {}),
                        })

            except httpx.HTTPError as e:
                logger.error(f"HTTP OCR 请求失败: {e}")
            except Exception as e:
                logger.error(f"HTTP OCR 处理失败: {e}")

        # 根据 target_fields 匹配字段
        fields = self._match_fields(all_results, target_fields, user_prompt)

        return {
            "fields": fields,
            "raw_json": {
                "fields": fields,
                "all_detections": all_results,
                "bboxes": [r["bbox"] for r in all_results],
            },
            "bboxes": [r["bbox"] for r in all_results],
        }

    def _parse_fields_from_prompt(self, user_prompt: str) -> list[dict]:
        """从 user_prompt 解析目标字段"""
        fields = []
        pattern = r'- (\S+)：(.+)'
        matches = re.findall(pattern, user_prompt)
        for match in matches:
            field_name, description = match
            fields.append({
                "name": field_name,
                "description": description,
            })
        return fields

    def _match_fields(self, detections: list[dict], target_fields: list[dict], user_prompt: str) -> list[dict]:
        """根据检测结果匹配目标字段"""
        fields = []

        if not target_fields:
            for det in detections:
                fields.append({
                    "field_name": f"text_{len(fields)}",
                    "field_value": det["text"],
                    "confidence": det["confidence"],
                    "bbox": det["bbox"],
                })
            return fields

        for target in target_fields:
            field_name = target["name"]
            description = target["description"]
            best_match = None
            best_score = 0

            for det in detections:
                text = det["text"].lower()
                desc_lower = description.lower()

                score = 0
                desc_keywords = re.split(r'[，。、,\s]+', desc_lower)
                for kw in desc_keywords:
                    if kw and len(kw) > 1 and kw in text:
                        score += len(kw)

                if score > best_score:
                    best_score = score
                    best_match = det

            if best_match and best_score > 0:
                fields.append({
                    "field_name": field_name,
                    "field_value": best_match["text"],
                    "confidence": best_match["confidence"],
                    "bbox": best_match["bbox"],
                })
            else:
                fields.append({
                    "field_name": field_name,
                    "field_value": "",
                    "confidence": 0.0,
                    "bbox": None,
                })

        return fields


class OCRError(Exception):
    """OCR 处理错误"""
    pass


class OCRTimeoutError(OCRError):
    """OCR 超时错误"""
    pass


class AliyunOCRClient:
    """阿里云 OCR 客户端"""

    def __init__(self):
        self.timeout = settings.OCR_TIMEOUT
        self.access_key_id = settings.ALIYUN_ACCESS_KEY_ID
        self.access_key_secret = settings.ALIYUN_ACCESS_KEY_SECRET
        self.region = settings.ALIYUN_REGION
        self.endpoint = settings.ALIYUN_OCR_ENDPOINT

    async def recognize(
        self,
        image_paths: list[str],
        system_prompt: str,
        user_prompt: str,
        model_name: str = "aliyun-ocr",
    ) -> dict[str, Any]:
        """
        调用阿里云 OCR API 进行识别

        Args:
            image_paths: MinIO 文件路径列表
            system_prompt: 系统提示
            user_prompt: 用户提示
            model_name: 模型名称

        Returns:
            统一格式的 OCR 结果，包含真实 bbox 坐标
        """
        import re
        import base64
        import json
        import hashlib
        import hmac
        import urllib.parse
        from datetime import datetime
        from minio import Minio
        from aliyunsdkcore.client import AcsClient
        from aliyunsdkcore.request import CommonRequest

        # 解析目标字段
        target_fields = self._parse_fields_from_prompt(user_prompt)

        all_results = []

        for image_path in image_paths:
            try:
                # 从 MinIO 下载图片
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

                # 转为 base64
                image_b64 = base64.b64encode(image_data).decode()

                # 调用阿里云 OCR
                result = await self._call_aliyun_ocr(image_b64)

                if result and result.get("data"):
                    ocr_result = result["data"].get("results", [])
                    for item in ocr_result:
                        text = item.get("text", "")
                        confidence = item.get("confidence", 0.0)

                        # 阿里云 OCR 返回的 bbox 在 rotatedRect 中
                        rotated_rect = item.get("rotatedRect", {})
                        if rotated_rect:
                            angle = rotated_rect.get("angle", 0)
                            center = rotated_rect.get("center", {})
                            size = rotated_rect.get("size", {})

                            # 计算 bbox
                            cx = center.get("x", 0)
                            cy = center.get("y", 0)
                            w = size.get("width", 0)
                            h = size.get("height", 0)

                            all_results.append({
                                "text": text,
                                "confidence": confidence / 100.0 if confidence > 1 else confidence,
                                "bbox": {
                                    "x": float(cx - w / 2),
                                    "y": float(cy - h / 2),
                                    "width": float(w),
                                    "height": float(h),
                                    "angle": angle,
                                    "page": 1,
                                }
                            })
                        else:
                            all_results.append({
                                "text": text,
                                "confidence": confidence / 100.0 if confidence > 1 else confidence,
                                "bbox": None,
                            })

            except Exception as e:
                logger.error(f"阿里云 OCR 处理失败 {image_path}: {e}")

        # 匹配字段
        fields = self._match_fields(all_results, target_fields, user_prompt)

        return {
            "fields": fields,
            "raw_json": {
                "fields": fields,
                "all_detections": all_results,
                "bboxes": [r["bbox"] for r in all_results if r.get("bbox")],
            },
            "bboxes": [r["bbox"] for r in all_results if r.get("bbox")],
        }

    async def _call_aliyun_ocr(self, image_base64: str) -> dict:
        """使用阿里云 SDK 调用 OCR API"""
        from aliyunsdkcore.client import AcsClient
        from aliyunsdkocr.request.v20191230.RecognizeCharacterRequest import RecognizeCharacterRequest

        # 创建 SDK 客户端 (设置更长的超时)
        clt = AcsClient(
            self.access_key_id,
            self.access_key_secret,
            self.region
        )

        # 创建请求
        request = RecognizeCharacterRequest()
        request.set_accept_format('json')
        request.add_body_params('Image', image_base64)
        request.set_read_timeout(120)  # 2分钟超时

        # 发起请求
        response = clt.do_action(request)

        if response:
            result = json.loads(response.decode('utf-8'))
            return result
        else:
            raise OCRError("阿里云 OCR API 返回空响应")

    def _parse_fields_from_prompt(self, user_prompt: str) -> list[dict]:
        """从 user_prompt 解析目标字段"""
        fields = []
        pattern = r'- (\S+)：(.+)'
        matches = re.findall(pattern, user_prompt)
        for match in matches:
            field_name, description = match
            fields.append({
                "name": field_name,
                "description": description,
            })
        return fields

    def _match_fields(self, detections: list[dict], target_fields: list[dict], user_prompt: str) -> list[dict]:
        """根据检测结果匹配目标字段"""
        fields = []

        if not target_fields:
            for det in detections:
                fields.append({
                    "field_name": f"text_{len(fields)}",
                    "field_value": det["text"],
                    "confidence": det["confidence"],
                    "bbox": det["bbox"],
                })
            return fields

        for target in target_fields:
            field_name = target["name"]
            description = target["description"]
            best_match = None
            best_score = 0

            for det in detections:
                text = det["text"].lower()
                desc_lower = description.lower()

                score = 0
                desc_keywords = re.split(r'[，。、,\s]+', desc_lower)
                for kw in desc_keywords:
                    if kw and len(kw) > 1 and kw in text:
                        score += len(kw)

                if score > best_score:
                    best_score = score
                    best_match = det

            if best_match and best_score > 0:
                fields.append({
                    "field_name": field_name,
                    "field_value": best_match["text"],
                    "confidence": best_match["confidence"],
                    "bbox": best_match["bbox"],
                })
            else:
                fields.append({
                    "field_name": field_name,
                    "field_value": "",
                    "confidence": 0.0,
                    "bbox": None,
                })

        return fields


class PPOCRv6Client:
    """PP-OCRv6 Studio 客户端（本地 PP-OCRv6 模型，适合中文文档/表格识别）"""

    async def recognize(
        self,
        image_paths: list[str],
        system_prompt: str,
        user_prompt: str,
        model_name: str = "ppocrv6",
    ) -> dict[str, Any]:
        """调用 PP-OCRv6 Studio API 进行 OCR"""
        import httpx
        from minio import Minio

        results = []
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
            except Exception as e:
                raise OCRError(f"读取图片失败 {path}: {str(e)}")

            filename = path.split("/")[-1]
            content_type = "image/png" if filename.endswith(".png") else "image/jpeg"

            try:
                async with httpx.AsyncClient(timeout=settings.OCR_TIMEOUT) as client:
                    resp = await client.post(
                        f"{settings.PPOCRV6_BASE_URL}/ocr",
                        files={"file": (filename, image_data, content_type)},
                        params={"save": "false"},
                    )
                    if resp.status_code != 200:
                        raise OCRError(f"PPOCRv6 响应异常: {resp.status_code} {resp.text[:200]}")

                    data = resp.json()
                    lines = data.get("lines", [])
                    text = data.get("text", "") or "\n".join(
                        l.get("text", "") for l in lines
                    )
                    results.append({
                        "text": text,
                        "lines": lines,
                        "tables": data.get("tables", []),
                    })
            except httpx.TimeoutException:
                raise OCRError(f"PPOCRv6 请求超时: {path}")
            except OCRError:
                raise
            except Exception as e:
                raise OCRError(f"PPOCRv6 识别失败 {path}: {str(e)}")

        return self._parse_results(results)

    def _parse_results(self, results: list[dict]) -> dict[str, Any]:
        """解析 PPOCRv6 结果为统一格式

        PP-OCRv6 返回格式: lines[].text, lines[].box ([x, y, w, h])
        无 confidence 字段，默认为 1.0
        """
        all_text_parts = []
        all_fields = []

        for r in results:
            all_text_parts.append(r.get("text", ""))
            for line in r.get("lines", []):
                all_fields.append({
                    "field_name": "",
                    "field_value": line.get("text", ""),
                    "confidence": line.get("confidence", 1.0),
                    "bbox": line.get("box"),
                })

        full_text = "\n".join(all_text_parts)
        return {
            "text": full_text,
            "fields": all_fields,
            "raw": results,
        }


def get_ocr_client(provider: str):
    """
    根据 provider 获取对应的 OCR 客户端

    Args:
        provider: "internal" | "ollama" | "paddleocr" | "http" | "aliyun" | "ppocrv6"

    Returns:
        对应的 OCR 客户端实例
    """
    if provider == "internal":
        logger.info("使用院内 OCR 客户端")
        return InternalOCRClient()
    elif provider == "ollama":
        logger.info("使用 Ollama OCR 客户端")
        return OllamaOCRClient()
    elif provider == "paddleocr":
        logger.info("使用 PaddleOCR 客户端")
        return PaddleOCRClient()
    elif provider == "http":
        logger.info("使用 HTTP OCR 客户端 (PaddleOCR Server)")
        return HTTPOCRClient(api_url=settings.PADDLEOCR_SERVER_URL)
    elif provider == "aliyun":
        logger.info("使用阿里云 OCR 客户端")
        return AliyunOCRClient()
    elif provider == "ppocrv6":
        logger.info("使用 PP-OCRv6 Studio 客户端")
        return PPOCRv6Client()
    else:
        # 默认使用 PP-OCRv6
        logger.warning(f"未知的 provider: {provider}，默认使用 PP-OCRv6")
        return PPOCRv6Client()
