-- 全流程 E2E 测试数据构造（真实表链路）
-- 范围：档案批次 -> 档案 -> 档案文件(多页) -> OCR任务 -> 子任务 -> 识别结果 -> 字段结果

BEGIN;

DO $$
DECLARE
  v_now_text text := to_char(now(), 'YYYYMMDDHH24MISS');
  v_batch_id bigint;
  v_archive_id bigint;
  v_task_id bigint;
  v_subtask_id bigint;
  v_result_id bigint;
  v_template_id bigint := 8;
  v_template_version_id bigint;
  v_business_id text;
  v_task_no text;
  v_subtask_no text;
  v_file_uuid_1 text;
  v_file_uuid_2 text;
BEGIN
  SELECT id
    INTO v_template_version_id
  FROM bdc_template_version
  WHERE template_id = v_template_id
  ORDER BY id DESC
  LIMIT 1;

  IF v_template_version_id IS NULL THEN
    RAISE EXCEPTION '模板 % 未找到可用版本', v_template_id;
  END IF;

  v_business_id := 'BIZ-E2E-' || v_now_text;
  v_task_no := 'OCR-E2E-' || v_now_text;
  v_subtask_no := 'SUB-E2E-' || v_now_text;
  v_file_uuid_1 := 'e2e-' || v_now_text || '-p1';
  v_file_uuid_2 := 'e2e-' || v_now_text || '-p2';

  INSERT INTO bdc_archive_batch (
    batch_no, batch_name, division_id, source_type, archive_type, query_conditions,
    total_count, status, created_by, category, is_deleted
  ) VALUES (
    'E2E-BATCH-' || v_now_text,
    'E2E全流程测试批次-' || v_now_text,
    1,
    '1100',
    'CURRENT_CERT',
    json_build_object('scenario', 'fullflow', 'operator', 'codex', 'trace_id', v_now_text),
    1,
    'READY',
    1,
    'registered',
    FALSE
  ) RETURNING id INTO v_batch_id;

  INSERT INTO bdc_archive (
    business_id, business_type, division_id, archive_type, batch_id, archive_code, archive_title,
    datasource, page_count, has_file, file_status, source_data, is_deleted
  ) VALUES (
    v_business_id,
    '不动产登记',
    1,
    'CURRENT_CERT',
    v_batch_id,
    'ARCH-E2E-' || v_now_text,
    '现权证核验样本-' || v_now_text,
    '1100',
    2,
    TRUE,
    'READY',
    json_build_object(
      'owner_name', '张三',
      'location', '海淀区测试路1号',
      'certificate_no', '京(2026)海不动产权第1234567号'
    ),
    FALSE
  ) RETURNING id INTO v_archive_id;

  INSERT INTO bdc_archive_file (
    division_id, archive_id, file_uuid, file_name, file_path, file_size, file_type, page_number,
    width, height, dpi, is_preprocessed, storage_location, is_deleted
  ) VALUES
  (
    1, v_archive_id, v_file_uuid_1, '现权证_第1页.png',
    '/e2e/fullflow/' || v_now_text || '/page-1.png',
    523112, 'image/png', 1, 2480, 3508, 300, TRUE, 'minio', FALSE
  ),
  (
    1, v_archive_id, v_file_uuid_2, '现权证_第2页.png',
    '/e2e/fullflow/' || v_now_text || '/page-2.png',
    498877, 'image/png', 2, 2480, 3508, 300, TRUE, 'minio', FALSE
  );

  INSERT INTO bdc_ocr_task (
    task_no, division_id, task_type, task_mode, business_id, batch_id, archive_type,
    template_id, template_version_id, total_count, completed_count, success_count, failed_count,
    cancelled_count, status, progress, priority, priority_str, description, concurrency, is_deleted, created_by
  ) VALUES (
    v_task_no, 1, 'BATCH', 'MANUAL', v_business_id, v_batch_id, 'CURRENT_CERT',
    v_template_id, v_template_version_id, 1, 1, 1, 0, 0,
    'COMPLETED', 100.0, '0', 'NORMAL', 'E2E全流程自动化任务', 5, FALSE, 1
  ) RETURNING id INTO v_task_id;

  INSERT INTO bdc_ocr_subtask (
    task_id, subtask_no, business_id, archive_id, archive_type, division_id, template_version_id,
    file_uuids, page_count, status, retry_count, max_retry, queue_name, queued_at, started_at,
    completed_at, processing_time, message_id, processing_time_ms, is_deleted
  ) VALUES (
    v_task_id, v_subtask_no, v_business_id, v_archive_id, 'CURRENT_CERT', 1, v_template_version_id,
    v_file_uuid_1 || ',' || v_file_uuid_2, 2, 'COMPLETED', 0, 3, 'ocr_tasks',
    now(), now(), now(), 1234, 'msg-e2e-' || v_now_text, 1234, FALSE
  ) RETURNING id INTO v_subtask_id;

  INSERT INTO bdc_ocr_result (
    subtask_id, business_id, business_type, division_id, archive_id, archive_type, archive_code,
    archive_file_uuids, template_version_id, ocr_result_json, parse_status, audit_status, audit_type,
    is_synced, ocr_template_id
  ) VALUES (
    v_subtask_id, v_business_id, '不动产登记', 1, v_archive_id, 'CURRENT_CERT',
    'ARCH-E2E-' || v_now_text,
    jsonb_build_array(v_file_uuid_1, v_file_uuid_2),
    v_template_version_id,
    jsonb_build_object(
      '房屋所有权人', '张三',
      '坐落', '海淀区测试路1号',
      '登记时间', '2026-05-10',
      '证号', '京(2026)海不动产权第1234567号'
    ),
    'success', 'pending', 'manual', FALSE, v_template_id
  ) RETURNING id INTO v_result_id;

  INSERT INTO bdc_ocr_result_fields (
    ocr_result_id, field_key, field_category, field_value, field_confidence, field_bbox, field_page,
    parent_key, line_index, audit_status, review_status, review_result, field_path, source_name, field_order,
    field_type, division_id
  ) VALUES
  (
    v_result_id, 'owner_name', 'SCALAR', '张三', 0.96, '[12,18,48,26]'::jsonb, 1,
    NULL, 0, 'pending', 'pending', NULL, '房屋所有权人', '所有权人', 1, 'scalar', 1
  ),
  (
    v_result_id, 'location', 'SCALAR', '海淀区测试路1号', 0.92, '[11,34,78,45]'::jsonb, 1,
    NULL, 0, 'pending', 'pending', NULL, '坐落', '坐落', 2, 'scalar', 1
  ),
  (
    v_result_id, 'registration_date', 'SCALAR', '2026-05-10', 0.89, '[10,52,39,60]'::jsonb, 2,
    NULL, 0, 'pending', 'pending', NULL, '登记时间', '登簿时间', 1, 'scalar', 1
  ),
  (
    v_result_id, 'certificate_no', 'SCALAR', '京(2026)海不动产权第1234567号', 0.94, '[8,70,88,82]'::jsonb, 2,
    NULL, 0, 'pending', 'pending', NULL, '证号', '不动产权证号', 2, 'scalar', 1
  );

  RAISE NOTICE 'E2E seed done: batch_id=%, archive_id=%, task_id=%, subtask_id=%, result_id=%',
    v_batch_id, v_archive_id, v_task_id, v_subtask_id, v_result_id;
END $$;

COMMIT;
