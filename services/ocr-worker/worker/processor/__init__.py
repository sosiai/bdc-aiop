"""
OCR 处理器

核心处理逻辑
"""
import json
import time
from datetime import datetime, timezone
from typing import Any

import httpx

from worker.core.config import settings
from worker.core.db import db
from worker.ollama import get_ocr_client, OCRError, OCRTimeoutError


class ResultHandler:
    """OCR 结果处理器"""

    async def update_subtask_start(self, subtask_id: int) -> None:
        """更新子任务开始处理"""
        await db.execute(
            """
            UPDATE ocr_subtasks
            SET status = 'PROCESSING', started_at = $1
            WHERE id = $2
            """,
            datetime.now(timezone.utc),
            subtask_id,
        )

    async def update_subtask_success(
        self,
        subtask_id: int,
        result_json: dict[str, Any],
        processing_time_ms: int,
    ) -> None:
        """更新子任务成功完成"""
        await db.execute(
            """
            UPDATE ocr_subtasks
            SET status = 'COMPLETED', completed_at = $1,
                processing_time_ms = $2, result_json = $3,
                error_message = NULL
            WHERE id = $4
            """,
            datetime.now(timezone.utc),
            processing_time_ms,
            json.dumps(result_json),
            subtask_id,
        )
        await self._update_task_progress(subtask_id)

    async def update_subtask_failure(
        self,
        subtask_id: int,
        error_message: str,
        processing_time_ms: int,
        retry_count: int,
    ) -> None:
        """更新子任务失败"""
        status = "FAILED" if retry_count >= settings.OCR_MAX_RETRIES else "PENDING"
        await db.execute(
            """
            UPDATE ocr_subtasks
            SET status = $1, completed_at = $2,
                processing_time_ms = $3, error_message = $4,
                retry_count = $5
            WHERE id = $6
            """,
            status,
            datetime.now(timezone.utc),
            processing_time_ms,
            error_message,
            retry_count,
            subtask_id,
        )
        if status == "FAILED":
            await self._update_task_progress(subtask_id)

    async def _update_task_progress(self, subtask_id: int) -> None:
        """更新主任务的完成进度"""
        row = await db.fetchrow(
            "SELECT task_id FROM ocr_subtasks WHERE id = $1", subtask_id
        )
        if not row:
            return

        task_id = row["task_id"]

        completed = await db.fetchval(
            "SELECT COUNT(*) FROM ocr_subtasks WHERE task_id = $1 AND status = 'COMPLETED'",
            task_id,
        )
        failed = await db.fetchval(
            "SELECT COUNT(*) FROM ocr_subtasks WHERE task_id = $1 AND status = 'FAILED'",
            task_id,
        )
        total = await db.fetchval(
            "SELECT COUNT(*) FROM ocr_subtasks WHERE task_id = $1", task_id
        )

        progress = int(((completed + failed) / total) * 100) if total > 0 else 0

        if completed + failed == total:
            status = "COMPLETED" if failed == 0 else "COMPLETED_WITH_ERRORS"
            completed_at = datetime.now(timezone.utc)
        else:
            status = "PROCESSING"
            completed_at = None

        await db.execute(
            """
            UPDATE ocr_tasks
            SET completed_count = $1, failed_count = $2,
                progress = $3, status = $4, completed_at = $5
            WHERE id = $6
            """,
            completed, failed, progress, status, completed_at, task_id,
        )

    async def notify_result(
        self,
        subtask_id: int,
        status: str,
        result_json: dict[str, Any] | None = None,
        error_message: str | None = None,
    ) -> None:
        """通知 OCR-API 结果"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                await client.post(
                    f"{settings.OCR_API_URL}/api/v1/dg/ocr/tasks/subtasks/{subtask_id}/result",
                    json={
                        "status": status,
                        "result_json": result_json,
                        "error_message": error_message,
                    },
                )
        except httpx.HTTPError:
            pass


result_handler = ResultHandler()


class OCRProcessor:
    """OCR 处理器"""

    async def process_task(self, payload: dict[str, Any]) -> None:
        """
        处理 OCR 任务

        Args:
            payload: MQ 消息 payload，包含：
                - subtask_id: 子任务ID
                - file_paths: MinIO 文件路径列表
                - model_provider: 模型提供者 (internal/ollama/custom)
                - model_name: 模型名称
                - system_prompt: 系统提示词
                - user_prompt: 用户提示词
        """
        subtask_id = int(payload["subtask_id"])
        file_paths = payload.get("file_paths", [])
        model_provider = payload.get("model_provider", "ollama")  # 默认使用 ollama
        model_name = payload.get("model_name", "qwen2-vl")
        system_prompt = payload.get("system_prompt", "")
        user_prompt = payload.get("user_prompt", "")

        start_time = time.time()

        row = await db.fetchrow(
            "SELECT retry_count FROM ocr_subtasks WHERE id = $1", subtask_id
        )
        retry_count = row["retry_count"] or 0 if row else 0

        await result_handler.update_subtask_start(subtask_id)

        # 根据 provider 获取对应的 OCR 客户端
        ocr_client = get_ocr_client(model_provider)

        last_error = None
        for attempt in range(retry_count, settings.OCR_MAX_RETRIES):
            try:
                ocr_result = await ocr_client.recognize(
                    image_paths=file_paths,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    model_name=model_name,
                )

                processing_time_ms = int((time.time() - start_time) * 1000)
                await result_handler.update_subtask_success(
                    subtask_id=subtask_id,
                    result_json=ocr_result,
                    processing_time_ms=processing_time_ms,
                )
                await result_handler.notify_result(
                    subtask_id=subtask_id,
                    status="SUCCESS",
                    result_json=ocr_result,
                )
                return

            except OCRTimeoutError as e:
                last_error = str(e)
            except OCRError as e:
                last_error = str(e)
            except Exception as e:
                last_error = f"未知错误: {str(e)}"

            retry_count = attempt + 1
            await db.execute(
                """
                UPDATE ocr_subtasks
                SET retry_count = $1, error_message = $2
                WHERE id = $3
                """,
                retry_count,
                f"重试 {retry_count}/{settings.OCR_MAX_RETRIES}: {last_error}",
                subtask_id,
            )

        # 超过最大重试次数
        processing_time_ms = int((time.time() - start_time) * 1000)
        await result_handler.update_subtask_failure(
            subtask_id=subtask_id,
            error_message=f"超过最大重试次数. 最后错误: {last_error}",
            processing_time_ms=processing_time_ms,
            retry_count=retry_count,
        )
        await result_handler.notify_result(
            subtask_id=subtask_id,
            status="FAILED",
            error_message=last_error,
        )


ocr_processor = OCRProcessor()
