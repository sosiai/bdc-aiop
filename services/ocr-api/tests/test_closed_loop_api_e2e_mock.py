from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.api import deps
from app.api.routes import tasks
from app.main import app


@pytest.mark.asyncio
async def test_closed_loop_api_e2e_mock(async_client, monkeypatch):
    """
    模拟完整闭环：
    1) 批次编排创建任务
    2) 子任务结果回写
    3) 失败子任务重试
    4) OCR 结果重解析补偿
    5) 标准值回查补偿
    """
    async def _fake_get_db():
        yield SimpleNamespace()

    app.dependency_overrides[deps.get_db] = _fake_get_db

    try:
        # Step 1: pipeline/batch
        monkeypatch.setattr(
            tasks.archive_client,
            "get_archives_by_batch",
            AsyncMock(return_value=[{"id": 1, "has_file": True}]),
        )
        monkeypatch.setattr(
            tasks,
            "create_pipeline_task",
            AsyncMock(return_value=SimpleNamespace(data={"task_id": "101", "deduplicated": False})),
        )

        resp_batch = await async_client.post(
            "/api/v1/dg/ocr/tasks/pipeline/batch",
            json={"batch_id": 77, "division_id": 2},
            headers={"x-user-id": "1", "x-division-ids": "2"},
        )
        assert resp_batch.status_code == 201
        assert resp_batch.json()["data"]["success_count"] == 1

        # Step 2: subtask result callback
        monkeypatch.setattr(
            tasks.crud,
            "update_subtask_from_worker_result",
            AsyncMock(
                return_value=(
                    SimpleNamespace(id=21),
                    SimpleNamespace(status=SimpleNamespace(value="COMPLETED"), progress=100.0),
                )
            ),
        )
        resp_result = await async_client.post(
            "/api/v1/dg/ocr/tasks/subtasks/21/result",
            json={"status": "SUCCESS", "result_json": {"ok": True}, "processing_time_ms": 300},
        )
        assert resp_result.status_code == 200
        assert resp_result.json()["success"] is True

        # Step 3: retry failed subtask
        monkeypatch.setattr(
            tasks.crud,
            "retry_subtask",
            AsyncMock(return_value=(SimpleNamespace(id=21, retry_count=1), SimpleNamespace(id=101))),
        )
        resp_retry_subtask = await async_client.post("/api/v1/dg/ocr/tasks/subtasks/21/retry")
        assert resp_retry_subtask.status_code == 200
        assert resp_retry_subtask.json()["data"]["retry_count"] == 1

        # Step 4: retry parse
        monkeypatch.setattr(
            tasks.crud,
            "retry_parse_ocr_result",
            AsyncMock(return_value=(SimpleNamespace(id=301, parse_status="completed", parse_error=None), 6, 4)),
        )
        resp_retry_parse = await async_client.post("/api/v1/dg/ocr/tasks/results/301/retry-parse")
        assert resp_retry_parse.status_code == 200
        body = resp_retry_parse.json()
        assert body["data"]["fields_count"] == 6
        assert body["data"]["unions_count"] == 4

        monkeypatch.setattr(
            tasks.crud,
            "retry_lookup_ocr_result",
            AsyncMock(
                return_value=(
                    SimpleNamespace(id=301, lookup_status="completed", lookup_error=None),
                    {"field_updated": 4, "union_updated": 2},
                )
            ),
        )
        resp_retry_lookup = await async_client.post("/api/v1/dg/ocr/tasks/results/301/retry-lookup")
        assert resp_retry_lookup.status_code == 200
        lookup_body = resp_retry_lookup.json()
        assert lookup_body["data"]["field_updated"] == 4
        assert lookup_body["data"]["union_updated"] == 2
    finally:
        app.dependency_overrides.clear()
