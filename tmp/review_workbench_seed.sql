BEGIN;

INSERT INTO bdc_permission (perm_code, perm_name, resource_type, action, description, created_at)
SELECT 'ocr:review:audit', '审阅工作台', 'ocr', 'audit', 'OCR审阅工作台访问权限', NOW()
WHERE NOT EXISTS (
  SELECT 1 FROM bdc_permission WHERE perm_code = 'ocr:review:audit'
);

INSERT INTO bdc_menu (
  name, code, path, component, icon, order_num, menu_type, parent_id,
  is_visible, is_cache, is_affix, description, created_at, updated_at
)
SELECT
  '审阅工作台',
  'ocr-review-workbench',
  '/data-governance/ocr/review-workbench',
  '/systems/data_governance/ocr/pages/ReviewWorkbenchPage',
  'FileText',
  7,
  'menu',
  1,
  true,
  false,
  false,
  'OCR识别结果审阅工作台',
  NOW(),
  NOW()
WHERE NOT EXISTS (
  SELECT 1 FROM bdc_menu WHERE code = 'ocr-review-workbench'
);

UPDATE bdc_menu
SET
  name = '审阅工作台',
  path = '/data-governance/ocr/review-workbench',
  component = '/systems/data_governance/ocr/pages/ReviewWorkbenchPage',
  icon = 'FileText',
  order_num = 7,
  menu_type = 'menu',
  parent_id = 1,
  is_visible = true,
  updated_at = NOW()
WHERE code = 'ocr-review-workbench';

INSERT INTO bdc_role_menu (role_id, menu_id, created_at)
SELECT r.id, m.id, NOW()
FROM bdc_role r
CROSS JOIN bdc_menu m
WHERE m.code = 'ocr-review-workbench'
  AND r.role_code IN ('admin', 'data_auditor', 'archivist')
  AND NOT EXISTS (
    SELECT 1 FROM bdc_role_menu x WHERE x.role_id = r.id AND x.menu_id = m.id
  );

INSERT INTO bdc_role_permission (role_id, permission_id, created_at)
SELECT r.id, p.id, NOW()
FROM bdc_role r
CROSS JOIN bdc_permission p
WHERE p.perm_code = 'ocr:review:audit'
  AND r.role_code IN ('admin', 'data_auditor', 'archivist')
  AND NOT EXISTS (
    SELECT 1 FROM bdc_role_permission x WHERE x.role_id = r.id AND x.permission_id = p.id
  );

INSERT INTO bdc_ocr_result (
  subtask_id, business_id, business_type, division_id, archive_id, archive_type,
  archive_code, archive_file_uuids, ocr_result_json, parse_status,
  audit_status, audit_type, is_synced, created_at, updated_at
)
SELECT
  1,
  'BIZ-REVIEW-001',
  'SALES',
  2,
  4,
  'SALES_CONTRACT',
  'AR-SALES-0001',
  '{}'::jsonb,
  '{
    "坐落":{"name":"座落","value":"海淀区测试路1号","bbox":[100,120,300,180],"page":1},
    "房屋所有权人":{"name":"所有权人","value":"张三","bbox":[120,200,260,240],"page":1},
    "房屋信息":[
      {"建筑面积":{"name":"建筑面积(m2)","value":"89.6","bbox":[360,430,430,470],"page":1},
       "楼幢号":{"name":"楼号或幢号","value":"3-1","bbox":[90,430,150,470],"page":1}}
    ]
  }'::jsonb,
  'completed',
  'pending',
  'manual',
  false,
  NOW(),
  NOW()
WHERE NOT EXISTS (
  SELECT 1 FROM bdc_ocr_result WHERE business_id = 'BIZ-REVIEW-001'
);

INSERT INTO bdc_ocr_result_fields (
  ocr_result_id, field_key, field_category, field_path, source_name, field_order,
  field_type, field_value, field_confidence, field_bbox, field_page, parent_key,
  line_index, audit_status, review_status, created_at
)
SELECT
  r.id,
  '坐落',
  'SCALAR',
  '坐落',
  '座落',
  1,
  'scalar',
  '海淀区测试路1号',
  0.96,
  '[100,120,300,180]'::jsonb,
  1,
  NULL,
  0,
  'pending',
  'pending',
  NOW()
FROM bdc_ocr_result r
WHERE r.business_id = 'BIZ-REVIEW-001'
  AND NOT EXISTS (
    SELECT 1 FROM bdc_ocr_result_fields f
    WHERE f.ocr_result_id = r.id AND f.field_key = '坐落'
  );

INSERT INTO bdc_ocr_result_fields (
  ocr_result_id, field_key, field_category, field_path, source_name, field_order,
  field_type, field_value, field_confidence, field_bbox, field_page, parent_key,
  line_index, audit_status, review_status, created_at
)
SELECT
  r.id,
  '房屋所有权人',
  'SCALAR',
  '房屋所有权人',
  '所有权人',
  2,
  'scalar',
  '张三',
  0.92,
  '[120,200,260,240]'::jsonb,
  1,
  NULL,
  0,
  'pending',
  'pending',
  NOW()
FROM bdc_ocr_result r
WHERE r.business_id = 'BIZ-REVIEW-001'
  AND NOT EXISTS (
    SELECT 1 FROM bdc_ocr_result_fields f
    WHERE f.ocr_result_id = r.id AND f.field_key = '房屋所有权人'
  );

INSERT INTO bdc_ocr_result_fields (
  ocr_result_id, field_key, field_category, field_path, source_name, field_order,
  field_type, field_value, field_confidence, field_bbox, field_page, parent_key,
  line_index, audit_status, review_status, created_at
)
SELECT
  r.id,
  '建筑面积',
  'OBJECT',
  '房屋信息[0].建筑面积',
  '建筑面积(m2)',
  3,
  'array_item',
  '89.6',
  0.88,
  '[360,430,430,470]'::jsonb,
  1,
  '房屋信息',
  0,
  'pending',
  'pending',
  NOW()
FROM bdc_ocr_result r
WHERE r.business_id = 'BIZ-REVIEW-001'
  AND NOT EXISTS (
    SELECT 1 FROM bdc_ocr_result_fields f
    WHERE f.ocr_result_id = r.id
      AND f.field_key = '建筑面积'
      AND f.parent_key = '房屋信息'
  );

COMMIT;
