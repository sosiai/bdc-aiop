from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.api import deps
from app.api.routes import tasks
from app.main import app
from app.models import SubtaskStatus, TaskStatus


@pytest.mark.asyncio
async def test_retry_subtask_api_success(async_client):
    async def _fake_get_db():
        yield SimpleNamespace()

    app.dependency_overrides[deps.get_db] = _fake_get_db
    try:
        tasks.crud.retry_subtask = AsyncMock(
            return_value=(SimpleNamespace(id=21, retry_count=2), SimpleNamespace(id=8))
        )
        resp = await async_client.post("/api/v1/dg/ocr/tasks/subtasks/21/retry")
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["subtask_id"] == "21"
        assert body["data"]["retry_count"] == 2
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_retry_subtask_api_not_found(async_client):
    async def _fake_get_db():
        yield SimpleNamespace()

    app.dependency_overrides[deps.get_db] = _fake_get_db
    try:
        tasks.crud.retry_subtask = AsyncMock(return_value=(None, None))
        resp = await async_client.post("/api/v1/dg/ocr/tasks/subtasks/999/retry")
        assert resp.status_code == 404
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_retry_task_api_retry_failed_subtasks(async_client):
    async def _fake_get_db():
        yield SimpleNamespace()

    app.dependency_overrides[deps.get_db] = _fake_get_db
    try:
        subtask_failed_1 = SimpleNamespace(id=1, status=SubtaskStatus.FAILED)
        subtask_failed_2 = SimpleNamespace(id=2, status=SubtaskStatus.FAILED)
        subtask_completed = SimpleNamespace(id=3, status=SubtaskStatus.COMPLETED)
        task_obj = SimpleNamespace(
            id=88,
            status=TaskStatus.FAILED,
            subtasks=[subtask_failed_1, subtask_failed_2, subtask_completed],
        )

        tasks.crud.get_ocr_task = AsyncMock(return_value=task_obj)
        tasks.crud.retry_single_subtask = AsyncMock(side_effect=[True, False])

        resp = await async_client.post("/api/v1/dg/ocr/tasks/88/retry")
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["retry_count"] == 1
        assert task_obj.status == TaskStatus.PROCESSING
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_retry_parse_result_api_success(async_client):
    async def _fake_get_db():
        yield SimpleNamespace()

    app.dependency_overrides[deps.get_db] = _fake_get_db
    try:
        tasks.crud.retry_parse_ocr_result = AsyncMock(
            return_value=(SimpleNamespace(id=101, parse_status="completed", parse_error=None), 5, 3)
        )
        resp = await async_client.post("/api/v1/dg/ocr/tasks/results/101/retry-parse")
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["fields_count"] == 5
        assert body["data"]["unions_count"] == 3
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_retry_parse_result_api_failed(async_client):
    async def _fake_get_db():
        yield SimpleNamespace()

    app.dependency_overrides[deps.get_db] = _fake_get_db
    try:
        tasks.crud.retry_parse_ocr_result = AsyncMock(
            return_value=(SimpleNamespace(id=102, parse_status="failed", parse_error="bad json"), 0, 0)
        )
        resp = await async_client.post("/api/v1/dg/ocr/tasks/results/102/retry-parse")
        assert resp.status_code == 400
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_retry_parse_result_api_not_found(async_client):
    async def _fake_get_db():
        yield SimpleNamespace()

    app.dependency_overrides[deps.get_db] = _fake_get_db
    try:
        tasks.crud.retry_parse_ocr_result = AsyncMock(return_value=(None, 0, 0))
        resp = await async_client.post("/api/v1/dg/ocr/tasks/results/999/retry-parse")
        assert resp.status_code == 404
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_retry_lookup_result_api_success(async_client):
    async def _fake_get_db():
        yield SimpleNamespace()

    app.dependency_overrides[deps.get_db] = _fake_get_db
    try:
        tasks.crud.retry_lookup_ocr_result = AsyncMock(
            return_value=(SimpleNamespace(id=201, lookup_status="completed", lookup_error=None), {"field_updated": 2, "union_updated": 1})
        )
        resp = await async_client.post("/api/v1/dg/ocr/tasks/results/201/retry-lookup")
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["field_updated"] == 2
        assert body["data"]["union_updated"] == 1
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_retry_lookup_result_api_failed(async_client):
    async def _fake_get_db():
        yield SimpleNamespace()

    app.dependency_overrides[deps.get_db] = _fake_get_db
    try:
        tasks.crud.retry_lookup_ocr_result = AsyncMock(
            return_value=(SimpleNamespace(id=202, lookup_status="failed", lookup_error="source unavailable"), {"field_updated": 0, "union_updated": 0})
        )
        resp = await async_client.post("/api/v1/dg/ocr/tasks/results/202/retry-lookup")
        assert resp.status_code == 400
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_batch_retry_lookup_results_api_success(async_client):
    async def _fake_get_db():
        yield SimpleNamespace()

    app.dependency_overrides[deps.get_db] = _fake_get_db
    try:
        tasks.crud.batch_retry_lookup_ocr_results = AsyncMock(
            return_value={"processed": 2, "field_updated": 3, "union_updated": 2, "failed": 0}
        )
        resp = await async_client.post(
            "/api/v1/dg/ocr/tasks/results/batch-retry-lookup",
            json={"result_ids": [1, 2], "limit": 10, "include_failed": True},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["processed"] == 2
    finally:
        app.dependency_overrides.clear()
