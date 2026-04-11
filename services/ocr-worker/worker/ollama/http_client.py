"""
OCR Flow HTTP 客户端

调用外部 OCR 流程编排 HTTP 接口，支持心跳保活机制
"""
import asyncio
import json
import logging
from typing import Any

import aiohttp

logger = logging.getLogger(__name__)


class OCRError(Exception):
    """OCR 处理错误"""
    pass


class OCRTimeoutError(OCRError):
    """OCR 超时错误"""
    pass


class HttpOCRClient:
    """OCR Flow HTTP API 客户端，支持心跳保活"""

    def __init__(
        self,
        api_url: str,
        bearer_token: str,
        flow_id: str,
        timeout: int = 60,
        max_retries: int = 3,
        retry_delay: int = 2,
        system_env: dict[str, Any] | None = None,
        heartbeat_enabled: bool = False,
        heartbeat_url: str = "",
    ):
        """
        初始化 HttpOCRClient

        Args:
            api_url: OCR Flow API 地址
            bearer_token: 认证 Bearer Token
            flow_id: 流程 ID
            timeout: 请求超时时间（秒）
            max_retries: 最大重试次数
            retry_delay: 重试延迟（秒）
            system_env: 系统环境变量
            heartbeat_enabled: 是否启用心跳保活
            heartbeat_url: 心跳 URL
        """
        self.api_url = api_url
        self.bearer_token = bearer_token
        self.flow_id = flow_id
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.system_env = system_env or {}
        self.heartbeat_enabled = heartbeat_enabled
        self.heartbeat_url = heartbeat_url

        # 如果未配置心跳 URL，从 api_url 推导
        if self.heartbeat_enabled and not self.heartbeat_url:
            from urllib.parse import urlparse
            parsed = urlparse(api_url)
            self.heartbeat_url = f"{parsed.scheme}://{parsed.netloc}/health"

    def _build_headers(self) -> dict[str, str]:
        """构建请求头"""
        headers = {
            "Authorization": f"Bearer {self.bearer_token}",
            "Content-Type": "application/json",
        }
        if self.system_env:
            headers["systemEnv"] = json.dumps(self.system_env, ensure_ascii=False)
        return headers

    def _build_request_body(self, img_uuid: str, img_type: str, img_urls: list[str]) -> dict[str, Any]:
        """
        构建请求体

        Args:
            img_uuid: 图片 UUID
            img_type: 图片类型
            img_urls: 图片 URL 列表

        Returns:
            请求体字典
        """
        context: dict[str, Any] = {
            "imgUuid": img_uuid,
            "imgType": img_type,
        }
        # 根据 img_type 作为 key 存放 URLs
        context[img_type] = img_urls

        return {
            "flowId": self.flow_id,
            "context": context,
        }

    async def send_heartbeat(self) -> bool:
        """
        发送心跳请求，维持 OCR Flow 会话避免过期。

        Returns:
            True 表示成功，False 表示未启用或失败
        """
        if not self.heartbeat_enabled:
            return False

        url = self.heartbeat_url
        if not url:
            logger.warning("OCR Flow 心跳跳过：heartbeat_url 未配置")
            return False

        headers = {
            "Authorization": f"Bearer {self.bearer_token}",
        }
        if self.system_env:
            headers["systemEnv"] = json.dumps(self.system_env, ensure_ascii=False)

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=10),
                ) as resp:
                    if resp.status < 400:
                        logger.info(f"OCR Flow 心跳成功: {url}")
                        return True
                    logger.warning(f"OCR Flow 心跳返回 {resp.status}: {url}")
                    return False
        except Exception as e:
            logger.warning(f"OCR Flow 心跳失败: {e}")
            return False

    async def recognize(
        self,
        image_paths: list[str],
        img_uuid: str | None = None,
        img_type: str = "DEFAULT",
    ) -> dict[str, Any]:
        """
        调用 OCR Flow 接口进行识别

        Args:
            image_paths: MinIO 文件路径列表
            img_uuid: 图片 UUID（用于生成 imgUuid）
            img_type: 图片类型

        Returns:
            OCR 识别结果

        Raises:
            OCRError: OCR 处理错误
            OCRTimeoutError: OCR 超时错误
        """
        if not self.api_url or not self.bearer_token or not self.flow_id:
            raise OCRError("OCR Flow 配置不完整：api_url、bearer_token、flow_id 均不能为空")

        if not image_paths:
            raise OCRError("图片路径列表为空")

        # 使用 image_paths[0] 生成 imgUuid
        uuid_str = img_uuid or image_paths[0].split("/")[-1][:36]

        last_exception = None
        last_status_code = None

        for attempt in range(self.max_retries):
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.post(
                        self.api_url,
                        json=self._build_request_body(uuid_str, img_type, image_paths),
                        headers=self._build_headers(),
                        timeout=aiohttp.ClientTimeout(total=self.timeout),
                    ) as response:
                        status_code = response.status

                        if status_code == 200:
                            try:
                                response_data = await response.json()
                                logger.info(f"OCR Flow 调用成功: imgUuid={uuid_str}")

                                # 返回结构化结果
                                return {
                                    "fields": response_data.get("data", {}).get("fields", []),
                                    "raw_json": response_data,
                                }
                            except Exception as e:
                                logger.warning(f"解析 OCR Flow 响应失败: {e}")
                                # 如果响应无法解析，但状态码是 200，仍然视为成功
                                return {
                                    "fields": [],
                                    "raw_json": {},
                                    "parse_error": str(e),
                                }
                        else:
                            # 非 200 状态码
                            try:
                                error_text = await response.text()
                                logger.warning(
                                    f"OCR Flow 调用返回非 200: status={status_code}, response={error_text[:200]}"
                                )
                            except Exception:
                                pass

                            last_status_code = status_code
                            last_exception = f"HTTP {status_code}"

                            if attempt < self.max_retries - 1:
                                await asyncio.sleep(self.retry_delay)
                            else:
                                raise OCRError(f"OCR Flow 调用失败: HTTP {status_code}")

            except asyncio.TimeoutError:
                last_exception = f"请求超时 (尝试 {attempt + 1}/{self.max_retries})"
                logger.error(f"OCR Flow 调用超时: imgUuid={uuid_str}, {last_exception}")
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(self.retry_delay)
                else:
                    raise OCRTimeoutError(f"OCR Flow 请求超时 ({self.timeout}s)")

            except aiohttp.ClientError as e:
                last_exception = f"连接失败: {str(e)}"
                logger.error(f"OCR Flow 连接失败: imgUuid={uuid_str}, {last_exception}")
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(self.retry_delay)
                else:
                    raise OCRError(f"OCR Flow 连接失败: {str(e)}")

            except OCRError:
                # 直接重新抛出已知的 OCRError
                raise
            except Exception as e:
                last_exception = str(e)
                logger.error(f"OCR Flow 调用异常: imgUuid={uuid_str}, error={e}", exc_info=True)
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(self.retry_delay)
                else:
                    raise OCRError(f"OCR Flow 调用异常: {str(e)[:100]}")

        # 所有重试都失败
        raise OCRError(f"OCR Flow 调用失败: {last_exception or '未知错误'}")


def get_http_ocr_client(
    api_url: str,
    bearer_token: str,
    flow_id: str,
    timeout: int = 60,
    max_retries: int = 3,
    retry_delay: int = 2,
    system_env: dict[str, Any] | None = None,
    heartbeat_enabled: bool = False,
    heartbeat_url: str = "",
) -> HttpOCRClient:
    """
    工厂函数：创建 HttpOCRClient 实例

    Args:
        api_url: OCR Flow API 地址
        bearer_token: 认证 Bearer Token
        flow_id: 流程 ID
        timeout: 请求超时时间（秒）
        max_retries: 最大重试次数
        retry_delay: 重试延迟（秒）
        system_env: 系统环境变量
        heartbeat_enabled: 是否启用心跳保活
        heartbeat_url: 心跳 URL

    Returns:
        HttpOCRClient 实例
    """
    return HttpOCRClient(
        api_url=api_url,
        bearer_token=bearer_token,
        flow_id=flow_id,
        timeout=timeout,
        max_retries=max_retries,
        retry_delay=retry_delay,
        system_env=system_env,
        heartbeat_enabled=heartbeat_enabled,
        heartbeat_url=heartbeat_url,
    )
