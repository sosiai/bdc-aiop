from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.api import deps
from app.api.routes import tasks
from app.main import app


@pytest.mark.asyncio
async def test_pipeline_api_e2e_mock(async_client):
    async def _fake_get_db():
        yield SimpleNamespace()

    app.dependency_overrides[deps.get_db] = _fake_get_db

    try:
        monkey_archive = {"id": 1, "archive_type": "BDC_DOC", "business_id": "BIZ-1", "division_id": 2}
        monkey_template = SimpleNamespace(
            id=10,
            archive_type="BDC_DOC",
            model_name="qwen2-vl",
            model_provider=SimpleNamespace(value="ollama"),
        )
        monkey_version = SimpleNamespace(
            id=101,
            system_prompt="sys",
            user_prompt="usr",
            output_schema={"type": "object"},
        )
        monkey_task = SimpleNamespace(
            id=11,
            started_at=None,
            status=None,
            failed_count=0,
            progress=0.0,
            completed_at=None,
        )
        monkey_subtask = SimpleNamespace(
            id=22,
            message_id=None,
            status=None,
            error_message=None,
        )

        tasks.archive_client.get_archive = AsyncMock(return_value=monkey_archive)
        tasks.archive_client.preprocess_archive = AsyncMock(return_value={"success": True})
        tasks.archive_client.get_archive_files = AsyncMock(return_value=[{"file_path": "/a/b/c.jpg"}])
        tasks.crud.find_template_for_archive_type = AsyncMock(return_value=monkey_template)
        tasks.crud.get_active_template_version = AsyncMock(return_value=monkey_version)
        tasks.crud.get_latest_template_version = AsyncMock(return_value=None)
        tasks.crud.find_active_task_for_archive_template = AsyncMock(return_value=None)
        tasks.crud.create_ocr_task = AsyncMock(return_value=monkey_task)
        tasks.crud.create_ocr_subtask = AsyncMock(return_value=monkey_subtask)
        tasks.mq_producer.publish_task = AsyncMock(return_value="msg-1")

        resp = await async_client.post(
            "/api/v1/dg/ocr/tasks/pipeline",
            json={"archive_id": 1, "division_id": 2, "preprocess_first": True},
            headers={"x-user-id": "1", "x-division-ids": "2"},
        )
        assert resp.status_code == 201
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["task_id"] == "11"
        assert body["data"]["subtask_id"] == "22"
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_batch_pipeline_api_e2e_mock_success(async_client, monkeypatch):
    async def _fake_get_db():
        yield SimpleNamespace()

    app.dependency_overrides[deps.get_db] = _fake_get_db
    try:
        monkeypatch.setattr(
            tasks.archive_client,
            "get_archives_by_batch",
            AsyncMock(return_value=[{"id": 1, "has_file": True}, {"id": 2, "has_file": True}]),
        )
        monkeypatch.setattr(
            tasks,
            "create_pipeline_task",
            AsyncMock(
                side_effect=[
                    SimpleNamespace(data={"task_id": "101", "deduplicated": False}),
                    SimpleNamespace(data={"task_id": "102", "deduplicated": True}),
                ]
            ),
        )

        resp = await async_client.post(
            "/api/v1/dg/ocr/tasks/pipeline/batch",
            json={"batch_id": 88, "division_id": 2},
            headers={"x-user-id": "1", "x-division-ids": "2"},
        )
        assert resp.status_code == 201
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["success_count"] == 2
        assert body["data"]["failed_count"] == 0
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_batch_pipeline_api_e2e_mock_partial_failed(async_client, monkeypatch):
    async def _fake_get_db():
        yield SimpleNamespace()

    app.dependency_overrides[deps.get_db] = _fake_get_db
    try:
        monkeypatch.setattr(
            tasks.archive_client,
            "get_archives_by_batch",
            AsyncMock(return_value=[{"id": 1, "has_file": True}, {"id": 2, "has_file": True}]),
        )
        monkeypatch.setattr(
            tasks,
            "create_pipeline_task",
            AsyncMock(
                side_effect=[
                    SimpleNamespace(data={"task_id": "101", "deduplicated": False}),
                    tasks.HTTPException(status_code=404, detail="未匹配到可用模板"),
                ]
            ),
        )

        resp = await async_client.post(
            "/api/v1/dg/ocr/tasks/pipeline/batch",
            json={"batch_id": 88, "division_id": 2},
            headers={"x-user-id": "1", "x-division-ids": "2"},
        )
        assert resp.status_code == 201
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["success_count"] == 1
        assert body["data"]["failed_count"] == 1
    finally:
        app.dependency_overrides.clear()
