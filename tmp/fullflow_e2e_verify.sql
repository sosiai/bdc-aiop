-- 全流程 E2E 测试数据校验（可验证性报告SQL）

\echo '=== A. 最近E2E批次 ==='
SELECT id, batch_no, batch_name, division_id, archive_type, status, total_count, created_at
FROM bdc_archive_batch
WHERE batch_no LIKE 'E2E-BATCH-%'
ORDER BY id DESC
LIMIT 3;

\echo '=== B. 最近E2E链路完整性 ==='
WITH latest AS (
  SELECT id, batch_no
  FROM bdc_archive_batch
  WHERE batch_no LIKE 'E2E-BATCH-%'
  ORDER BY id DESC
  LIMIT 1
)
SELECT
  b.id AS batch_id,
  b.batch_no,
  a.id AS archive_id,
  a.business_id,
  t.id AS task_id,
  t.task_no,
  s.id AS subtask_id,
  s.subtask_no,
  r.id AS result_id,
  COUNT(f.id) AS field_count,
  MIN(f.review_status) AS min_review_status,
  MAX(f.review_status) AS max_review_status
FROM latest l
JOIN bdc_archive_batch b ON b.id = l.id
JOIN bdc_archive a ON a.batch_id = b.id
JOIN bdc_ocr_task t ON t.batch_id = b.id
JOIN bdc_ocr_subtask s ON s.task_id = t.id AND s.archive_id = a.id
JOIN bdc_ocr_result r ON r.subtask_id = s.id AND r.archive_id = a.id
LEFT JOIN bdc_ocr_result_fields f ON f.ocr_result_id = r.id
GROUP BY b.id, b.batch_no, a.id, a.business_id, t.id, t.task_no, s.id, s.subtask_no, r.id;

\echo '=== C. 最近E2E多页文件校验 ==='
WITH latest AS (
  SELECT id
  FROM bdc_archive_batch
  WHERE batch_no LIKE 'E2E-BATCH-%'
  ORDER BY id DESC
  LIMIT 1
)
SELECT
  af.archive_id,
  COUNT(*) AS file_count,
  MIN(af.page_number) AS min_page,
  MAX(af.page_number) AS max_page,
  STRING_AGG(af.file_name, ' | ' ORDER BY af.page_number) AS files
FROM latest l
JOIN bdc_archive a ON a.batch_id = l.id
JOIN bdc_archive_file af ON af.archive_id = a.id
GROUP BY af.archive_id;

\echo '=== D. 最近E2E字段详细（含bbox/page/分类） ==='
WITH latest_result AS (
  SELECT r.id
  FROM bdc_archive_batch b
  JOIN bdc_archive a ON a.batch_id = b.id
  JOIN bdc_ocr_result r ON r.archive_id = a.id
  WHERE b.batch_no LIKE 'E2E-BATCH-%'
  ORDER BY r.id DESC
  LIMIT 1
)
SELECT
  f.id,
  f.field_key,
  f.field_path,
  f.source_name,
  f.field_value,
  f.field_page,
  f.field_bbox,
  f.field_order,
  bf.field_category AS business_category
FROM latest_result lr
JOIN bdc_ocr_result_fields f ON f.ocr_result_id = lr.id
LEFT JOIN bdc_business_field bf ON bf.field_name = f.field_path
ORDER BY f.field_page, f.field_order, f.id;
