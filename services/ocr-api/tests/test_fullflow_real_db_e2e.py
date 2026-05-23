from __future__ import annotations

from unittest.mock import AsyncMock

import pytest
from sqlalchemy import text

from app.api import deps
from app.api.routes import tasks
from app.main import app


async def _seed_realdb_pipeline_entities(test_session, base_id: int, archive_type: str = "BDC_DOC") -> None:
    await test_session.execute(
        text(
            """
            INSERT INTO bdc_archive (
                id, business_id, business_type, division_id, archive_type, archive_type_name, batch_id,
                archive_code, archive_title, datasource, page_count, has_file, file_status, source_data,
                is_deleted, created_at, updated_at
            ) VALUES (
                :id, :business_id, 'TRANSFER', 2, :archive_type, '不动产档案', NULL,
                :archive_code, :archive_title, '1910', 1, TRUE, 'PENDING', '{}'::jsonb,
                FALSE, now(), now()
            ) ON CONFLICT (id) DO NOTHING
            """
        ),
        {
            "id": base_id,
            "business_id": f"BIZ-E2E-{base_id}",
            "archive_type": archive_type,
            "archive_code": f"ARC-E2E-{base_id}",
            "archive_title": f"real db e2e archive {base_id}",
        },
    )
    await test_session.execute(
        text(
            """
            INSERT INTO bdc_ocr_template (
                id, name, archive_type, archive_id, description, model_name, model_provider,
                system_prompt, user_prompt, output_schema, status, division_id, current_version,
                created_by, is_deleted, created_at, updated_at
            ) VALUES (
                :id, :name, :archive_type, NULL, :description, 'qwen2-vl', 'OLLAMA',
                NULL, NULL, '{}'::jsonb, 'OFFICIAL', 2, 1,
                NULL, FALSE, now(), now()
            ) ON CONFLICT (id) DO NOTHING
            """
        ),
        {
            "id": base_id,
            "name": f"tpl-realdb-e2e-{base_id}",
            "archive_type": archive_type,
            "description": f"real db e2e template {base_id}",
        },
    )
    await test_session.execute(
        text(
            """
            UPDATE bdc_ocr_template
            SET model_provider='OLLAMA', status='OFFICIAL', is_deleted=FALSE, updated_at=now()
            WHERE id=:id
            """
        ),
        {"id": base_id},
    )
    await test_session.execute(
        text(
            """
            INSERT INTO bdc_template_version (
                id, template_id, version, change_type, change_description, is_active,
                system_prompt, user_prompt, output_schema, division_id, created_at, updated_at
            ) VALUES (
                :id, :template_id, '1.0.0', 'MAJOR', 'real db e2e', TRUE,
                NULL, NULL, '{}'::jsonb, 2, now(), now()
            ) ON CONFLICT (id) DO NOTHING
            """
        ),
        {
            "id": base_id,
            "template_id": base_id,
        },
    )
    await test_session.execute(
        text(
            """
            UPDATE bdc_template_version
            SET change_type='MAJOR', is_active=TRUE, updated_at=now()
            WHERE id=:id
            """
        ),
        {"id": base_id},
    )
    await test_session.commit()


@pytest.mark.asyncio
async def test_fullflow_real_db_e2e_success(async_client, test_session):
    base_id = 991001
    await _seed_realdb_pipeline_entities(test_session, base_id)

    async def _fake_get_db():
        yield test_session

    app.dependency_overrides[deps.get_db] = _fake_get_db
    try:
        monkey_archive = {
            "id": base_id,
            "archive_type": "BDC_DOC",
            "business_id": f"BIZ-E2E-{base_id}",
            "division_id": 2,
        }
        tasks.archive_client.get_archive = AsyncMock(return_value=monkey_archive)
        tasks.archive_client.preprocess_archive = AsyncMock(return_value={"success": True})
        tasks.archive_client.get_archive_files = AsyncMock(
            return_value=[{"file_path": f"/mock/archive/{base_id}.jpg"}]
        )
        tasks.mq_producer.publish_task = AsyncMock(return_value=f"msg-e2e-{base_id}")

        pipeline_resp = await async_client.post(
            "/api/v1/dg/ocr/tasks/pipeline",
            json={
                "archive_id": base_id,
                "template_id": base_id,
                "priority": "NORMAL",
                "division_id": 2,
                "preprocess_first": True,
            },
            headers={"x-user-id": "1", "x-division-ids": "2"},
        )
        assert pipeline_resp.status_code == 201
        body = pipeline_resp.json()
        assert body["success"] is True
        task_id = int(body["data"]["task_id"])
        subtask_id = int(body["data"]["subtask_id"])

        dedup_resp = await async_client.post(
            "/api/v1/dg/ocr/tasks/pipeline",
            json={
                "archive_id": base_id,
                "template_id": base_id,
                "priority": "NORMAL",
                "division_id": 2,
            },
            headers={"x-user-id": "1", "x-division-ids": "2"},
        )
        assert dedup_resp.status_code == 201
        dedup_body = dedup_resp.json()
        assert dedup_body["data"]["deduplicated"] is True
        assert int(dedup_body["data"]["task_id"]) == task_id

        result_payload = {
            "status": "SUCCESS",
            "result_json": {
                "姓名": {"value": "张三", "confidence": 0.99},
                "证件号": {"value": "110101199001011234", "confidence": 0.98},
            },
            "processing_time_ms": 248,
        }
        result_resp = await async_client.post(
            f"/api/v1/dg/ocr/tasks/subtasks/{subtask_id}/result",
            json=result_payload,
        )
        assert result_resp.status_code == 200
        assert result_resp.json()["success"] is True

        result_id_row = await test_session.execute(
            text("SELECT id FROM bdc_ocr_result WHERE subtask_id=:subtask_id ORDER BY id DESC LIMIT 1"),
            {"subtask_id": subtask_id},
        )
        ocr_result_id = result_id_row.scalar_one()
        parse_resp = await async_client.post(
            f"/api/v1/dg/ocr/tasks/results/{ocr_result_id}/retry-parse"
        )
        assert parse_resp.status_code == 200
        parse_body = parse_resp.json()
        assert parse_body["success"] is True
        assert parse_body["data"]["parse_status"] == "completed"
        assert parse_body["data"]["fields_count"] >= 2

        state_row = await test_session.execute(
            text(
                """
                SELECT t.status, t.completed_count, t.failed_count, t.progress,
                       s.status, s.message_id, s.processing_time_ms,
                       r.parse_status, r.parse_error, r.is_processed
                FROM bdc_ocr_task t
                JOIN bdc_ocr_subtask s ON s.task_id = t.id
                JOIN bdc_ocr_result r ON r.subtask_id = s.id
                WHERE t.id = :task_id AND s.id = :subtask_id
                """
            ),
            {"task_id": task_id, "subtask_id": subtask_id},
        )
        (
            task_status,
            completed_count,
            failed_count,
            progress,
            subtask_status,
            message_id,
            processing_time_ms,
            parse_status,
            parse_error,
            is_processed,
        ) = state_row.one()
        assert task_status == "COMPLETED"
        assert completed_count == 1
        assert failed_count == 0
        assert float(progress) == 100.0
        assert subtask_status == "COMPLETED"
        assert message_id == f"msg-e2e-{base_id}"
        assert processing_time_ms == 248
        assert parse_status == "completed"
        assert parse_error is None
        assert is_processed == 1
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_fullflow_real_db_e2e_allow_reentry(async_client, test_session):
    base_id = 991101
    await _seed_realdb_pipeline_entities(test_session, base_id)

    async def _fake_get_db():
        yield test_session

    app.dependency_overrides[deps.get_db] = _fake_get_db
    try:
        monkey_archive = {
            "id": base_id,
            "archive_type": "BDC_DOC",
            "business_id": f"BIZ-E2E-{base_id}",
            "division_id": 2,
        }
        tasks.archive_client.get_archive = AsyncMock(return_value=monkey_archive)
        tasks.archive_client.preprocess_archive = AsyncMock(return_value={"success": True})
        tasks.archive_client.get_archive_files = AsyncMock(
            return_value=[{"file_path": f"/mock/archive/{base_id}.jpg"}]
        )
        tasks.mq_producer.publish_task = AsyncMock(return_value=f"msg-e2e-{base_id}")

        resp_1 = await async_client.post(
            "/api/v1/dg/ocr/tasks/pipeline",
            json={
                "archive_id": base_id,
                "template_id": base_id,
                "priority": "NORMAL",
                "division_id": 2,
            },
            headers={"x-user-id": "1", "x-division-ids": "2"},
        )
        assert resp_1.status_code == 201
        first_task_id = int(resp_1.json()["data"]["task_id"])

        resp_2 = await async_client.post(
            "/api/v1/dg/ocr/tasks/pipeline",
            json={
                "archive_id": base_id,
                "template_id": base_id,
                "priority": "NORMAL",
                "division_id": 2,
                "allow_reentry": True,
            },
            headers={"x-user-id": "1", "x-division-ids": "2"},
        )
        assert resp_2.status_code == 201
        second_task_id = int(resp_2.json()["data"]["task_id"])
        assert second_task_id != first_task_id
        assert resp_2.json()["data"]["deduplicated"] is False
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_fullflow_real_db_e2e_push_failed_writeback(async_client, test_session):
    base_id = 991201
    await _seed_realdb_pipeline_entities(test_session, base_id)

    async def _fake_get_db():
        yield test_session

    app.dependency_overrides[deps.get_db] = _fake_get_db
    try:
        monkey_archive = {
            "id": base_id,
            "archive_type": "BDC_DOC",
            "business_id": f"BIZ-E2E-{base_id}",
            "division_id": 2,
        }
        tasks.archive_client.get_archive = AsyncMock(return_value=monkey_archive)
        tasks.archive_client.preprocess_archive = AsyncMock(return_value={"success": True})
        tasks.archive_client.get_archive_files = AsyncMock(
            return_value=[{"file_path": f"/mock/archive/{base_id}.jpg"}]
        )
        tasks.mq_producer.publish_task = AsyncMock(side_effect=RuntimeError("mq unavailable"))

        resp = await async_client.post(
            "/api/v1/dg/ocr/tasks/pipeline",
            json={
                "archive_id": base_id,
                "template_id": base_id,
                "priority": "NORMAL",
                "division_id": 2,
                "allow_reentry": True,
            },
            headers={"x-user-id": "1", "x-division-ids": "2"},
        )
        assert resp.status_code == 502
        assert "OCR 任务推送失败" in resp.json()["detail"]

        state_row = await test_session.execute(
            text(
                """
                SELECT t.status, t.failed_count, t.progress, s.status, s.error_message
                FROM bdc_ocr_task t
                JOIN bdc_ocr_subtask s ON s.task_id = t.id
                WHERE s.archive_id=:archive_id
                ORDER BY t.id DESC
                LIMIT 1
                """
            ),
            {"archive_id": base_id},
        )
        task_status, failed_count, progress, subtask_status, error_message = state_row.one()
        assert task_status == "FAILED"
        assert failed_count == 1
        assert float(progress) == 100.0
        assert subtask_status == "FAILED"
        assert "MQ push failed" in (error_message or "")
    finally:
        app.dependency_overrides.clear()
