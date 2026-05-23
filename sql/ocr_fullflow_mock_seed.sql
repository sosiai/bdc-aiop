-- OCR full-flow mock seed data
-- Safe by design: insert-only, no DELETE/TRUNCATE/DROP.
-- Usage:
--   docker exec -i bdc-postgres psql -U postgres -d bdc_aiop -v ON_ERROR_STOP=1 < sql/ocr_fullflow_mock_seed.sql

BEGIN;

-- 1) Archive batch
INSERT INTO bdc_archive_batch (
    id, batch_no, batch_name, division_id, source_type, archive_type, archive_type_name,
    total_count, status, processed_count, success_count, failed_count, no_file_count,
    is_deleted, created_at, updated_at
) VALUES (
    900001, 'BATCH-MOCK-900001', 'OCR全链路Mock批次', 1, '1910', 'BDC_DOC', '不动产档案',
    1, 'PENDING', 0, 0, 0, 0,
    FALSE, now(), now()
) ON CONFLICT (id) DO NOTHING;

-- 2) Archive
INSERT INTO bdc_archive (
    id, business_id, business_type, division_id, archive_type, archive_type_name, batch_id,
    archive_code, archive_title, datasource, page_count, has_file, file_status, source_data,
    is_deleted, created_at, updated_at
) VALUES (
    900001, 'BIZ-MOCK-900001', 'TRANSFER', 2, 'BDC_DOC', '不动产档案', 900001,
    'ARC-MOCK-900001', 'OCR全链路Mock档案', '1910', 1, TRUE, 'PENDING', '{"mock": true}'::jsonb,
    FALSE, now(), now()
) ON CONFLICT (id) DO NOTHING;

-- 3) Archive file
INSERT INTO bdc_archive_file (
    id, division_id, archive_id, file_uuid, file_name, file_path, file_size, file_type, page_number,
    is_preprocessed, storage_location, has_task, pageno, is_deleted, created_at, updated_at
) VALUES (
    900001, 1, 900001, 'uuid-mock-900001', 'mock-doc-900001.jpg', '/mock/archive/900001.jpg', 1024, 'image/jpeg', 1,
    TRUE, 'minio', FALSE, 1, FALSE, now(), now()
) ON CONFLICT (id) DO NOTHING;

-- 4) OCR template
INSERT INTO bdc_ocr_template (
    id, name, archive_type, archive_id, description, model_name, model_provider,
    system_prompt, user_prompt, output_schema, status, current_version, division_id,
    is_deleted, created_at, updated_at
) VALUES (
    900001, 'OCR-MOCK-TPL-900001', 'BDC_DOC', 900001, 'OCR全链路Mock模板', 'qwen2-vl', 'ollama',
    '你是OCR识别助手', '提取核心字段', '{"type":"object","properties":{"owner_name":{"type":"string"},"certificate_no":{"type":"string"}}}'::jsonb,
    'official', 1, 1,
    FALSE, now(), now()
) ON CONFLICT (id) DO NOTHING;

-- 5) Template version
INSERT INTO bdc_template_version (
    id, template_id, version, change_type, change_description, is_active,
    system_prompt, user_prompt, output_schema, division_id, created_at, updated_at
) VALUES (
    900001, 900001, '1.0.0', 'major', 'mock seed version', TRUE,
    '你是OCR识别助手', '提取核心字段', '{"type":"object","properties":{"owner_name":{"type":"string"},"certificate_no":{"type":"string"}}}'::jsonb,
    1, now(), now()
) ON CONFLICT (id) DO NOTHING;

-- 6) OCR task
INSERT INTO bdc_ocr_task (
    id, task_no, task_type, priority, template_id, batch_id, description, division_id, concurrency,
    status, total_count, completed_count, failed_count, progress,
    is_deleted, created_at, updated_at
) VALUES (
    900001, 'OCR-MOCK-TASK-900001', 'batch', 'NORMAL', 900001, 900001, 'OCR全链路Mock任务', 1, 5,
    'PROCESSING', 1, 0, 0, 0,
    FALSE, now(), now()
) ON CONFLICT (id) DO NOTHING;

-- 7) OCR subtask
INSERT INTO bdc_ocr_subtask (
    id, task_id, subtask_no, business_id, archive_id, archive_type, division_id, template_version_id,
    status, retry_count, queue_name, message_id, img_batch,
    is_deleted, created_at, updated_at
) VALUES (
    900001, 900001, 'SUB-MOCK-900001', 'BIZ-MOCK-900001', 900001, 'BDC_DOC', 1, 900001,
    'COMPLETED', 0, 'ocr.priority.normal', 'msg-mock-900001', 1,
    FALSE, now(), now()
) ON CONFLICT (id) DO NOTHING;

-- 8) OCR raw result
INSERT INTO bdc_ocr_result (
    id, subtask_id, business_id, business_type, division_id, archive_id, archive_type,
    ocr_result_json, bizid, img_type, imgno, datasource, img_batch,
    parse_status, parse_error, audit_status, audit_type, is_synced,
    is_processed, created_at, updated_at
) VALUES (
    900001, 900001, 'BIZ-MOCK-900001', 'VALIDATION', 1, 900001, 'BDC_DOC',
    '{"fields":[{"name":"owner_name","value":"张三","confidence":0.99},{"name":"certificate_no","value":"证号-900001","confidence":0.97}]}'::jsonb,
    'BIZ-MOCK-900001', 'BDC_DOC', '900001', '1910', 1,
    'completed', NULL, 'pending', 'auto', FALSE,
    1, now(), now()
) ON CONFLICT (id) DO NOTHING;

-- 9) OCR structured fields
INSERT INTO bdc_ocr_result_fields (
    id, ocr_result_id, field_key, field_category, field_order, field_type, division_id,
    field_value, field_confidence, field_page, parent_key, line_index,
    audit_status, review_status, created_at
) VALUES
(
    900001, 900001, 'owner_name', 'SCALAR', 0, 'scalar', 1,
    '张三', 0.99, 1, NULL, 0,
    'pending', 'pending', now()
),
(
    900002, 900001, 'certificate_no', 'SCALAR', 1, 'scalar', 1,
    '证号-900001', 0.97, 1, NULL, 0,
    'pending', 'pending', now()
)
ON CONFLICT (id) DO NOTHING;

-- 10) OCR merged union
INSERT INTO bdc_ocr_result_union (
    id, ocr_result_id, business_id, business_type, division_id, archive_id, archive_type, ocr_template_id,
    business_field_id, business_field_name, field_value, field_confidence, source_field_key,
    audit_status, review_status, created_at
) VALUES
(
    900001, 900001, 'BIZ-MOCK-900001', 'VALIDATION', 1, 900001, 'BDC_DOC', 900001,
    'owner_name', '权利人姓名', '张三', 0.99, 'owner_name',
    'pending', 'pending', now()
),
(
    900002, 900001, 'BIZ-MOCK-900001', 'VALIDATION', 1, 900001, 'BDC_DOC', 900001,
    'certificate_no', '证号', '证号-900001', 0.97, 'certificate_no',
    'pending', 'pending', now()
)
ON CONFLICT (id) DO NOTHING;

COMMIT;
