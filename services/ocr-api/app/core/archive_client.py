"""
Archive API 客户端

用于 OCR-API 调用 archive-api 获取档案信息。
跨服务通信遵循宪章约束：只能通过 REST API，禁止直接 import 其他服务模块。
"""
import asyncio
import httpx
import os
from typing import Optional


class ArchiveApiClient:
    """Archive API 客户端"""

    def __init__(self):
        self.base_url: str = os.environ.get("ARCHIVE_API_URL", "http://localhost:8002")
        self.api_prefix: str = "/api/v1"

    async def get_archive(self, archive_id: int) -> Optional[dict]:
        """
        获取档案详情

        Args:
            archive_id: 档案ID

        Returns:
            档案信息字典，不存在返回 None
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                resp = await client.get(
                    f"{self.base_url}{self.api_prefix}/dg/archive/{archive_id}"
                )
                if resp.status_code == 200:
                    data = resp.json()
                    # archive-api 直接返回档案对象，不包装在 data 字段中
                    return data if isinstance(data, dict) and "id" in data else data.get("data")
                elif resp.status_code == 404:
                    return None
                else:
                    resp.raise_for_status()
            except httpx.HTTPError as e:
                raise HTTPException(
                    status_code=503,
                    detail=f"Archive API 调用失败: {str(e)}",
                )
        return None

    async def get_archive_batch(self, batch_id: int) -> Optional[dict]:
        """
        获取单个档案批次信息

        Args:
            batch_id: 批次ID

        Returns:
            批次信息字典，不存在返回 None
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                resp = await client.get(
                    f"{self.base_url}{self.api_prefix}/dg/archive/batches/{batch_id}"
                )
                if resp.status_code == 200:
                    data = resp.json()
                    return data if isinstance(data, dict) and "id" in data else data.get("data")
                elif resp.status_code == 404:
                    return None
                else:
                    resp.raise_for_status()
            except httpx.HTTPError as e:
                raise HTTPException(
                    status_code=503,
                    detail=f"Archive API 调用失败: {str(e)}",
                )
        return None

    async def get_archive_files(self, archive_id: int) -> list[dict]:
        """
        获取档案文件列表

        Args:
            archive_id: 档案ID

        Returns:
            文件信息字典列表
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                resp = await client.get(
                    f"{self.base_url}{self.api_prefix}/dg/archive/{archive_id}/files"
                )
                if resp.status_code == 200:
                    data = resp.json()
                    # Handle both list and dict response formats
                    if isinstance(data, list):
                        return data
                    return data.get("items", [])
                else:
                    resp.raise_for_status()
            except httpx.HTTPError as e:
                raise HTTPException(
                    status_code=503,
                    detail=f"Archive API 调用失败: {str(e)}",
                )
        return []

    async def get_archives_with_files_batch(
        self,
        archive_ids: list[int],
    ) -> dict[int, dict]:
        """
        批量获取档案及其文件信息（并行优化）

        Args:
            archive_ids: 档案ID列表

        Returns:
            {archive_id: {"archive": {...}, "files": [...]}}
        """
        async def fetch_one(archive_id: int) -> tuple[int, dict]:
            archive = await self.get_archive(archive_id)
            if archive:
                files = await self.get_archive_files(archive_id)
                return archive_id, {"archive": archive, "files": files}
            return archive_id, {"archive": None, "files": []}

        results = await asyncio.gather(*[fetch_one(aid) for aid in archive_ids])
        return {aid: data for aid, data in results}

    async def create_verification_task(self, task_data: dict) -> Optional[dict]:
        """
        创建校验任务

        Args:
            task_data: 校验任务数据，包含:
                - validation_id: 关联的验证任务ID
                - archive_id: 档案ID
                - field_name: 字段名称
                - ocr_value: OCR识别值
                - confidence: 置信度
                - verification_type: 校验类型 (LOW_CONFIDENCE/SAMPLE/FULL)

        Returns:
            创建的任务信息，失败返回 None
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                resp = await client.post(
                    f"{self.base_url}{self.api_prefix}/dg/verification/tasks",
                    json=task_data,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    return data.get("data") or data
                elif resp.status_code == 404:
                    return None
                else:
                    resp.raise_for_status()
            except httpx.HTTPError as e:
                raise HTTPException(
                    status_code=503,
                    detail=f"Archive API 调用失败: {str(e)}",
                )
        return None

    async def get_archives_by_batch(
        self,
        batch_id: int,
        division_id: int,
    ) -> list[dict]:
        """
        获取批次下所有档案

        Args:
            batch_id: 批次ID
            division_id: 区县ID

        Returns:
            档案信息字典列表
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                params = {
                    "batch_id": batch_id,
                    "has_file": True,
                }
                if division_id is not None:
                    params["division_id"] = division_id
                resp = await client.get(
                    f"{self.base_url}{self.api_prefix}/dg/archive",
                    params=params,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    # archive-api 直接返回 {total, items}，不包装在 data 字段中
                    if isinstance(data, dict) and "items" in data:
                        return data.get("items", [])
                    return data.get("data", {}).get("items", [])
                else:
                    resp.raise_for_status()
            except httpx.HTTPError as e:
                raise HTTPException(
                    status_code=503,
                    detail=f"Archive API 调用失败: {str(e)}",
                )
        return []

    async def get_archive_batches(self) -> list[dict]:
        """
        获取档案批次列表

        Returns:
            批次信息字典列表
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                page = 1
                page_size = 100
                batches: list[dict] = []

                while True:
                    resp = await client.get(
                        f"{self.base_url}{self.api_prefix}/dg/archive/batches",
                        params={"page": page, "page_size": page_size},
                    )
                    resp.raise_for_status()

                    data = resp.json()
                    if isinstance(data, dict) and "items" in data:
                        items = data.get("items", [])
                        total_pages = int(data.get("total_pages", 1) or 1)
                    else:
                        payload = data.get("data", {}) if isinstance(data, dict) else {}
                        items = payload.get("items", [])
                        total_pages = int(payload.get("total_pages", 1) or 1)

                    batches.extend(items)
                    if page >= total_pages:
                        break
                    page += 1

                return batches
            except httpx.HTTPError as e:
                raise HTTPException(
                    status_code=503,
                    detail=f"Archive API 调用失败: {str(e)}",
                )
        return []

    async def preprocess_archive(
        self,
        archive_id: int,
        *,
        force: bool = False,
        preprocess_type: str = "all",
    ) -> dict:
        """触发单档案预处理"""
        payload = {
            "force": force,
            "preprocess_type": preprocess_type,
        }
        async with httpx.AsyncClient(timeout=120.0) as client:
            try:
                resp = await client.post(
                    f"{self.base_url}{self.api_prefix}/dg/archive/archives/{archive_id}/preprocess",
                    json=payload,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    return data if isinstance(data, dict) else {}
                if resp.status_code == 404:
                    return {"success": False, "message": "档案不存在"}
                resp.raise_for_status()
            except httpx.HTTPError as e:
                raise HTTPException(
                    status_code=503,
                    detail=f"Archive API 调用失败: {str(e)}",
                )
        return {"success": False, "message": "预处理调用失败"}


class HTTPException(Exception):
    """HTTP 异常"""

    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


# 单例模式
archive_client = ArchiveApiClient()
