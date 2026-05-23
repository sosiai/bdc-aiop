from unittest.mock import patch

import pytest
from sqlalchemy import text

from app.api import deps
from app.main import app


@pytest.mark.asyncio
async def test_real_db_retry_lookup_e2e(async_client, test_session):
    async def _fake_get_db():
        yield test_session

    app.dependency_overrides[deps.get_db] = _fake_get_db

    try:
        await test_session.execute(
            text(
                """
                INSERT INTO bdc_data_source (
                    id, name, division_id, is_public, db_type, host, port, database_name, username, password_enc,
                    schema_name, is_active, created_at, updated_at
                ) VALUES (
                    991100, 'lookup-realdb', 2, FALSE, 'postgresql', 'localhost', 5432, 'mockdb', 'tester', 'tester',
                    'public', TRUE, now(), now()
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
                    991100, 'BIZ-LOOKUP-991100', 'TRANSFER', 2, 'BDC_DOC', '不动产档案', NULL,
                    'ARC-LOOKUP-991100', 'real db retry lookup test', '1910', 1, TRUE, 'PENDING', '{}'::jsonb,
                    FALSE, now(), now()
                ) ON CONFLICT (id) DO NOTHING
                """
            )
        )
        await test_session.execute(
            text(
                """
                INSERT INTO bdc_ocr_task (
                    id, task_no, task_type, priority, template_id, batch_id, description, division_id, concurrency,
                    status, total_count, completed_count, failed_count, progress, is_deleted, created_at, updated_at
                ) VALUES (
                    991100, 'OCR-LOOKUP-991100', 'batch', 'NORMAL', NULL, NULL, 'real db retry lookup test', 1, 1,
                    'COMPLETED', 2, 1, 0, 100, FALSE, now(), now()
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
                    991100, 991100, 'SUB-LOOKUP-991100', 'BIZ-LOOKUP-991100', 991100, 'BDC_DOC', 2, NULL,
                    'COMPLETED', 0, 'ocr.priority.normal', 'msg-lookup-991100', 1, FALSE, now(), now()
                ) ON CONFLICT (id) DO NOTHING
                """
            )
        )
        await test_session.execute(
            text(
                """
                INSERT INTO bdc_ocr_result (
                    id, subtask_id, business_id, business_type, division_id, archive_id, archive_type,
                    ocr_result_json, bizid, dyid, img_type, imgno, datasource, img_batch,
                    parse_status, parse_error, lookup_status, lookup_error, audit_status, audit_type,
                    is_synced, is_processed, created_at, updated_at
                ) VALUES (
                    991100, 991100, 'BIZ-LOOKUP-991100', 'TRANSFER', 2, 991100, 'BDC_DOC',
                    '{}'::jsonb, 'BIZ-LOOKUP-991100', 'DY-991100', 'BDC_DOC', 'IMG-991100', '1910', 1,
                    'completed', NULL, 'pending', NULL, 'pending', 'auto',
                    FALSE, 1, now(), now()
                ) ON CONFLICT (id) DO NOTHING
                """
            )
        )
        await test_session.execute(
            text(
                """
                INSERT INTO bdc_ocr_result_fields (
                    id, ocr_result_id, field_key, field_category, field_order, field_type, division_id,
                    field_value, business_id, bizid, img_type, imgno, dyid, img_batch, img_order,
                    img_width, img_height, bbox_x1, bbox_y1, bbox_x2, bbox_y2, page,
                    check_status, sync_status, is_processed, is_same, line_index,
                    audit_status, review_status, created_at
                ) VALUES (
                    991100, 991100, 'owner_name', 'SCALAR', 1, 'scalar', 2,
                    '张三', 'BIZ-LOOKUP-991100', 'BIZ-LOOKUP-991100', 'BDC_DOC', 'IMG-991100', 'DY-991100', 1, 1,
                    0, 0, 0, 0, 0, 0, 1,
                    0, 0, 0, 0, 0,
                    'pending', 'pending', now()
                ) ON CONFLICT (id) DO NOTHING
                """
            )
        )
        await test_session.execute(
            text(
                """
                INSERT INTO bdc_ocr_result_union (
                    id, ocr_result_id, business_id, business_type, division_id, archive_id, archive_type,
                    business_field_id, business_field_name, field_value, ori_field_value, is_same,
                    sync_status, img_type, imgno, dyid, audit_status, review_status, created_at
                ) VALUES (
                    991100, 991100, 'BIZ-LOOKUP-991100', 'TRANSFER', 2, 991100, 'BDC_DOC',
                    'owner_name', '权利人名称', '张三', NULL, 0,
                    0, 'BDC_DOC', 'IMG-991100', 'DY-991100', 'pending', 'pending', now()
                ) ON CONFLICT (id) DO NOTHING
                """
            )
        )
        await test_session.execute(
            text(
                """
                INSERT INTO bdc_ocr_lookup_rule (
                    id, name, field_scope, field_key, business_field_id, archive_type, division_id, data_source_id,
                    lookup_table, lookup_field, lookup_key_column, lookup_key_source, key_type, compare_type,
                    compare_config, priority, is_active, is_deleted, created_at, updated_at
                ) VALUES (
                    991100, 'owner-name-field', 'field', 'owner_name', NULL, 'BDC_DOC', 2, 991100,
                    'biz_owner', 'owner_name', 'bizid', 'bizid', 'string', 'exact',
                    '{}'::jsonb, 1, TRUE, FALSE, now(), now()
                ) ON CONFLICT (id) DO NOTHING
                """
            )
        )
        await test_session.execute(
            text(
                """
                INSERT INTO bdc_ocr_lookup_rule (
                    id, name, field_scope, field_key, business_field_id, archive_type, division_id, data_source_id,
                    lookup_table, lookup_field, lookup_key_column, lookup_key_source, key_type, compare_type,
                    compare_config, priority, is_active, is_deleted, created_at, updated_at
                ) VALUES (
                    991101, 'owner-name-union', 'union', NULL, 'owner_name', 'BDC_DOC', 2, 991100,
                    'biz_owner', 'owner_name', 'bizid', 'bizid', 'string', 'exact',
                    '{}'::jsonb, 1, TRUE, FALSE, now(), now()
                ) ON CONFLICT (id) DO NOTHING
                """
            )
        )
        await test_session.commit()

        with patch(
            "app.crud.external_db_manager.lookup_one",
            side_effect=["张三", "张三"],
        ):
            resp = await async_client.post("/api/v1/dg/ocr/tasks/results/991100/retry-lookup")

        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["field_updated"] == 1
        assert body["data"]["union_updated"] == 1

        row = await test_session.execute(
            text(
                """
                SELECT r.lookup_status, f.ori_field_value, f.is_same, u.ori_field_value, u.is_same
                FROM bdc_ocr_result r
                JOIN bdc_ocr_result_fields f ON f.ocr_result_id = r.id
                JOIN bdc_ocr_result_union u ON u.ocr_result_id = r.id
                WHERE r.id = 991100
                """
            )
        )
        lookup_status, field_ori, field_same, union_ori, union_same = row.one()
        assert lookup_status == "completed"
        assert field_ori == "张三"
        assert field_same == 1
        assert union_ori == "张三"
        assert union_same == 1
    finally:
        app.dependency_overrides.clear()
