BEGIN;

-- 1) 先停用当前全局启用档案类型（仅公共+无区县）
UPDATE bdc_archive_type
SET is_active = FALSE,
    updated_at = NOW()
WHERE is_public = TRUE
  AND division_id IS NULL
  AND is_active = TRUE;

-- 2) 写入标准拼音简写编码（可重复执行）
INSERT INTO bdc_archive_type (
  type_code,
  type_name,
  sort_order,
  is_public,
  division_id,
  is_active,
  match_logic,
  priority,
  created_at,
  updated_at
)
VALUES
  ('djsqs', '登记申请书', 10, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('xfwqz', '现权证', 20, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('yfwqz', '原权证', 30, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('mmht', '买卖合同', 40, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('sltz', '受理通知', 50, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('slpz', '受理凭证', 60, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('lzpz', '领证凭证', 70, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('txqz', '他项权证', 80, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('crht', '出让合同', 90, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('djdcb', '地籍调查表', 100, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('fwdjb', '房屋登记表', 110, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('qz', '权证', 120, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('qs', '契税', 130, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('sps', '审批书', 140, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('shyj', '审核意见', 150, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('tddjsqs', '土地登记申请书', 160, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('tdspb', '土地审批表', 170, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('xtdz', '现土地证', 180, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('ytdz', '原土地证', 190, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('chbg', '测绘报告', 200, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('chcg', '测绘成果', 210, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('fesm', '份额说明', 220, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('gyfwczxy', '共有房屋持证协议', 230, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('jgysbab', '竣工验收备案表', 240, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('jgysz', '竣工验收证', 250, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('mfsfzm', '买房身份证明', 260, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('qjdc', '权籍调查', 270, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW()),
  ('fjjsb', '房价计算表', 280, TRUE, NULL, TRUE, 'any', 0, NOW(), NOW())
ON CONFLICT (type_code) DO UPDATE
SET type_name = EXCLUDED.type_name,
    sort_order = EXCLUDED.sort_order,
    is_public = TRUE,
    division_id = NULL,
    is_active = TRUE,
    match_logic = EXCLUDED.match_logic,
    priority = EXCLUDED.priority,
    updated_at = NOW();

COMMIT;
