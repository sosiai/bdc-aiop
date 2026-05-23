import pytest
from sqlalchemy import text

from app.api import deps
from app.main import app


@pytest.mark.asyncio
async def test_real_db_retry_parse_e2e(async_client, test_session):
    """
    真实数据库联调用例：
    - 使用 seed 的 ocr_result_id=900001
    - 人工置为 parse failed
    - 调用 retry-parse 接口验证状态恢复
    """
    async def _fake_get_db():
        yield test_session

    app.dependency_overrides[deps.get_db] = _fake_get_db

    # 准备真实库数据（不依赖预置 seed）
    try:
        await test_session.execute(
            text(
                """
                INSERT INTO bdc_ocr_task (
                    id, task_no, task_type, priority, template_id, batch_id, description, division_id, concurrency,
                    status, total_count, completed_count, failed_count, progress, is_deleted, created_at, updated_at
                ) VALUES (
                    990001, 'OCR-REALDB-990001', 'batch', 'NORMAL', NULL, NULL, 'real db retry parse test', 1, 1,
                    'PROCESSING', 2, 0, 0, 0, FALSE, now(), now()
                ) ON CONFLICT (id) DO NOTHING
                """
            )
        )
        await test_session.execute(
            text(
                """
                INSERT INTO bdc_archive (
                    id, business_id, business_type, division_id, archive_type, archive_type_name, batch_id,
                    archive_code, archive_title, datasource, page_count, has_file, file_status, source_data,
                    is_deleted, created_at, updated_at
                ) VALUES (
                    990001, 'BIZ-REALDB-990001', 'TRANSFER', 2, 'BDC_DOC', '不动产档案', NULL,
                    'ARC-REALDB-990001', 'real db retry parse test', '1910', 1, TRUE, 'PENDING', '{}'::jsonb,
                    FALSE, now(), now()
                ) ON CONFLICT (id) DO NOTHING
                """
            )
        )
        await test_session.execute(
            text(
                """
                INSERT INTO bdc_ocr_subtask (
                    id, task_id, subtask_no, business_id, archive_id, archive_type, division_id, template_version_id,
                    status, retry_count, queue_name, message_id, img_batch, is_deleted, created_at, updated_at
                ) VALUES (
                    990001, 990001, 'SUB-REALDB-990001', 'BIZ-REALDB-990001', 990001, 'BDC_DOC', 2, NULL,
                    'COMPLETED', 0, 'ocr.priority.normal', 'msg-realdb-990001', 1, FALSE, now(), now()
                ) ON CONFLICT (id) DO NOTHING
                """
            )
        )
        await test_session.execute(
            text(
                """
                INSERT INTO bdc_ocr_result (
                    id, subtask_id, business_id, business_type, division_id, archive_id, archive_type,
                    ocr_result_json, bizid, img_type, imgno, datasource, img_batch,
                    parse_status, parse_error, audit_status, audit_type, is_synced, is_processed, created_at, updated_at
                ) VALUES (
                    990001, 990001, 'BIZ-REALDB-990001', 'VALIDATION', 2, 990001, 'BDC_DOC',
                    '{}'::jsonb,
                    'BIZ-REALDB-990001', 'BDC_DOC', '990001', '1910', 1,
                    'failed', 'manual failed', 'pending', 'auto', FALSE, 2, now(), now()
                ) ON CONFLICT (id) DO NOTHING
                """
            )
        )
        await test_session.commit()

        resp = await async_client.post("/api/v1/dg/ocr/tasks/results/990001/retry-parse")
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["ocr_result_id"] == "990001"
        assert body["data"]["parse_status"] == "completed"

        row = await test_session.execute(
            text("SELECT parse_status, parse_error, is_processed FROM bdc_ocr_result WHERE id=990001")
        )
        parse_status, parse_error, is_processed = row.one()
        assert parse_status == "completed"
        assert parse_error is None
        assert is_processed == 1
    finally:
        app.dependency_overrides.clear()
