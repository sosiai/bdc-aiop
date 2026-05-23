from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException

from app.api.routes import tasks
from app.models import ModelProvider
from app.schemas import OcrPipelineCreate
from app.schemas import OcrBatchPipelineCreate


def _mock_template(template_id: int = 10):
    return SimpleNamespace(
        id=template_id,
        archive_type="BDC_DOC",
        model_name="qwen2-vl",
        model_provider=ModelProvider.OLLAMA,
    )


def _mock_version(version_id: int = 101):
    return SimpleNamespace(
        id=version_id,
        system_prompt="sys",
        user_prompt="usr",
        output_schema={"type": "object"},
    )


@pytest.mark.asyncio
async def test_pipeline_success_auto_template(monkeypatch):
    monkeypatch.setattr(tasks.archive_client, "get_archive", AsyncMock(return_value={"id": 1, "archive_type": "BDC_DOC", "business_id": "BIZ-1", "division_id": 2}))
    monkeypatch.setattr(tasks.archive_client, "preprocess_archive", AsyncMock(return_value={"success": True}))
    monkeypatch.setattr(tasks.archive_client, "get_archive_files", AsyncMock(return_value=[{"file_path": "/a/b/c.jpg"}]))
    monkeypatch.setattr(tasks.crud, "find_template_for_archive_type", AsyncMock(return_value=_mock_template()))
    monkeypatch.setattr(tasks.crud, "get_active_template_version", AsyncMock(return_value=_mock_version()))
    monkeypatch.setattr(tasks.crud, "get_latest_template_version", AsyncMock(return_value=None))
    monkeypatch.setattr(tasks.crud, "find_active_task_for_archive_template", AsyncMock(return_value=None))
    monkeypatch.setattr(tasks.crud, "create_ocr_task", AsyncMock(return_value=SimpleNamespace(id=11)))
    monkeypatch.setattr(tasks.crud, "create_ocr_subtask", AsyncMock(return_value=SimpleNamespace(id=22, message_id=None)))
    monkeypatch.setattr(tasks.mq_producer, "publish_task", AsyncMock(return_value="msg-1"))

    req = OcrPipelineCreate(archive_id=1, division_id=2)
    resp = await tasks.create_pipeline_task(session=SimpleNamespace(), request=req, user_info={"division_ids": [2]})
    assert resp.success is True
    assert resp.data["task_id"] == "11"
    assert resp.data["deduplicated"] is False


@pytest.mark.asyncio
async def test_pipeline_template_not_found(monkeypatch):
    monkeypatch.setattr(tasks.archive_client, "get_archive", AsyncMock(return_value={"id": 1, "archive_type": "UNKNOWN", "division_id": 1}))
    monkeypatch.setattr(tasks.archive_client, "preprocess_archive", AsyncMock(return_value={"success": True}))
    monkeypatch.setattr(tasks.crud, "find_template_for_archive_type", AsyncMock(return_value=None))

    with pytest.raises(HTTPException) as exc:
        await tasks.create_pipeline_task(
            session=SimpleNamespace(),
            request=OcrPipelineCreate(archive_id=1, division_id=1),
            user_info={"division_ids": [1]},
        )
    assert exc.value.status_code == 404


@pytest.mark.asyncio
async def test_pipeline_preprocess_failed(monkeypatch):
    monkeypatch.setattr(tasks.archive_client, "get_archive", AsyncMock(return_value={"id": 1, "archive_type": "BDC_DOC", "division_id": 1}))
    monkeypatch.setattr(tasks.archive_client, "preprocess_archive", AsyncMock(return_value={"success": False, "message": "bad file"}))

    with pytest.raises(HTTPException) as exc:
        await tasks.create_pipeline_task(
            session=SimpleNamespace(),
            request=OcrPipelineCreate(archive_id=1, division_id=1),
            user_info={"division_ids": [1]},
        )
    assert exc.value.status_code == 400
    assert "预处理失败" in exc.value.detail


@pytest.mark.asyncio
async def test_pipeline_dedup(monkeypatch):
    monkeypatch.setattr(tasks.archive_client, "get_archive", AsyncMock(return_value={"id": 1, "archive_type": "BDC_DOC", "division_id": 1}))
    monkeypatch.setattr(tasks.archive_client, "preprocess_archive", AsyncMock(return_value={"success": True}))
    monkeypatch.setattr(tasks.crud, "find_template_for_archive_type", AsyncMock(return_value=_mock_template()))
    monkeypatch.setattr(tasks.crud, "get_active_template_version", AsyncMock(return_value=_mock_version()))
    monkeypatch.setattr(tasks.crud, "find_active_task_for_archive_template", AsyncMock(return_value=SimpleNamespace(id=88)))

    resp = await tasks.create_pipeline_task(
        session=SimpleNamespace(),
        request=OcrPipelineCreate(archive_id=1, division_id=1),
        user_info={"division_ids": [1]},
    )
    assert resp.data["task_id"] == "88"
    assert resp.data["deduplicated"] is True


@pytest.mark.asyncio
async def test_pipeline_push_failed(monkeypatch):
    monkeypatch.setattr(tasks.archive_client, "get_archive", AsyncMock(return_value={"id": 1, "archive_type": "BDC_DOC", "business_id": "BIZ-1", "division_id": 1}))
    monkeypatch.setattr(tasks.archive_client, "preprocess_archive", AsyncMock(return_value={"success": True}))
    monkeypatch.setattr(tasks.archive_client, "get_archive_files", AsyncMock(return_value=[{"file_path": "/a/b/c.jpg"}]))
    monkeypatch.setattr(tasks.crud, "find_template_for_archive_type", AsyncMock(return_value=_mock_template()))
    monkeypatch.setattr(tasks.crud, "get_active_template_version", AsyncMock(return_value=_mock_version()))
    monkeypatch.setattr(tasks.crud, "get_latest_template_version", AsyncMock(return_value=None))
    monkeypatch.setattr(tasks.crud, "find_active_task_for_archive_template", AsyncMock(return_value=None))
    task_obj = SimpleNamespace(
        id=11,
        status=None,
        failed_count=0,
        progress=0.0,
        completed_at=None,
    )
    subtask_obj = SimpleNamespace(
        id=22,
        message_id=None,
        status=None,
        error_message=None,
    )
    monkeypatch.setattr(tasks.crud, "create_ocr_task", AsyncMock(return_value=task_obj))
    monkeypatch.setattr(tasks.crud, "create_ocr_subtask", AsyncMock(return_value=subtask_obj))
    monkeypatch.setattr(tasks.mq_producer, "publish_task", AsyncMock(side_effect=RuntimeError("mq down")))

    with pytest.raises(HTTPException) as exc:
        await tasks.create_pipeline_task(
            session=SimpleNamespace(),
            request=OcrPipelineCreate(archive_id=1, division_id=1),
            user_info={"division_ids": [1]},
        )
    assert exc.value.status_code == 502
    assert "推送失败" in exc.value.detail
    assert task_obj.status == tasks.TaskStatus.FAILED
    assert subtask_obj.status == tasks.SubtaskStatus.FAILED


@pytest.mark.asyncio
async def test_pipeline_no_file_path(monkeypatch):
    monkeypatch.setattr(tasks.archive_client, "get_archive", AsyncMock(return_value={"id": 1, "archive_type": "BDC_DOC", "business_id": "BIZ-1", "division_id": 1}))
    monkeypatch.setattr(tasks.archive_client, "preprocess_archive", AsyncMock(return_value={"success": True}))
    monkeypatch.setattr(tasks.archive_client, "get_archive_files", AsyncMock(return_value=[{"file_path": ""}]))
    monkeypatch.setattr(tasks.crud, "find_template_for_archive_type", AsyncMock(return_value=_mock_template()))
    monkeypatch.setattr(tasks.crud, "get_active_template_version", AsyncMock(return_value=_mock_version()))
    monkeypatch.setattr(tasks.crud, "find_active_task_for_archive_template", AsyncMock(return_value=None))

    with pytest.raises(HTTPException) as exc:
        await tasks.create_pipeline_task(
            session=SimpleNamespace(),
            request=OcrPipelineCreate(archive_id=1, division_id=1),
            user_info={"division_ids": [1]},
        )
    assert exc.value.status_code == 400
    assert "文件路径" in exc.value.detail


@pytest.mark.asyncio
async def test_pipeline_allow_reentry_bypass_dedup(monkeypatch):
    monkeypatch.setattr(tasks.archive_client, "get_archive", AsyncMock(return_value={"id": 1, "archive_type": "BDC_DOC", "business_id": "BIZ-1", "division_id": 1}))
    monkeypatch.setattr(tasks.archive_client, "preprocess_archive", AsyncMock(return_value={"success": True}))
    monkeypatch.setattr(tasks.archive_client, "get_archive_files", AsyncMock(return_value=[{"file_path": "/a/b/c.jpg"}]))
    monkeypatch.setattr(tasks.crud, "find_template_for_archive_type", AsyncMock(return_value=_mock_template()))
    monkeypatch.setattr(tasks.crud, "get_active_template_version", AsyncMock(return_value=_mock_version()))
    monkeypatch.setattr(tasks.crud, "get_latest_template_version", AsyncMock(return_value=None))
    monkeypatch.setattr(tasks.crud, "find_active_task_for_archive_template", AsyncMock(return_value=SimpleNamespace(id=88)))
    monkeypatch.setattr(tasks.crud, "create_ocr_task", AsyncMock(return_value=SimpleNamespace(id=11)))
    monkeypatch.setattr(tasks.crud, "create_ocr_subtask", AsyncMock(return_value=SimpleNamespace(id=22, message_id=None)))
    monkeypatch.setattr(tasks.mq_producer, "publish_task", AsyncMock(return_value="msg-1"))

    resp = await tasks.create_pipeline_task(
        session=SimpleNamespace(),
        request=OcrPipelineCreate(archive_id=1, division_id=1, allow_reentry=True),
        user_info={"division_ids": [1]},
    )
    assert resp.data["task_id"] == "11"
    assert resp.data["deduplicated"] is False


@pytest.mark.asyncio
async def test_batch_pipeline_success(monkeypatch):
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

    resp = await tasks.create_batch_pipeline_tasks(
        session=SimpleNamespace(),
        request=OcrBatchPipelineCreate(batch_id=88, division_id=1),
        user_info={"division_ids": [1]},
    )
    assert resp.success is True
    assert resp.data["success_count"] == 2
    assert resp.data["failed_count"] == 0


@pytest.mark.asyncio
async def test_batch_pipeline_partial_failed(monkeypatch):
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
                HTTPException(status_code=404, detail="未匹配到可用模板"),
            ]
        ),
    )

    resp = await tasks.create_batch_pipeline_tasks(
        session=SimpleNamespace(),
        request=OcrBatchPipelineCreate(batch_id=88, division_id=1),
        user_info={"division_ids": [1]},
    )
    assert resp.success is True
    assert resp.data["success_count"] == 1
    assert resp.data["failed_count"] == 1
    assert resp.data["failed_items"][0]["archive_id"] == 2
