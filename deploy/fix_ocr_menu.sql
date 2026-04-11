-- 修复 OCR 任务菜单导航
-- 将 "OCR任务" (或类似名称) 的路径从 /data-governance/template-validation 更新为 /data-governance/ocr/tasks

-- 查看当前 OCR 相关菜单
SELECT id, name, code, path, component FROM bdc_menu WHERE path LIKE '%ocr%' OR name LIKE '%OCR%' OR name LIKE '%任务%';

-- 更新 OCR 任务列表菜单路径
UPDATE bdc_menu
SET path = '/data-governance/ocr/tasks',
    component = '/systems/data_governance/ocr/pages/TaskListPage'
WHERE code = 'ocr-task-list';

-- 如果存在名为 "OCR任务" 的菜单，也更新它
UPDATE bdc_menu
SET path = '/data-governance/ocr/tasks',
    component = '/systems/data_governance/ocr/pages/TaskListPage'
WHERE name = 'OCR任务';

-- 确保 OCR 管理目录存在且路径正确
UPDATE bdc_menu
SET path = '/data-governance/ocr'
WHERE code = 'ocr' AND menu_type = 'directory';

-- 删除冲突管理菜单（功能未实现，不再需要）
DELETE FROM bdc_role_menu WHERE menu_id = (SELECT id FROM bdc_menu WHERE path = '/data-governance/conflict');
DELETE FROM bdc_menu WHERE path = '/data-governance/conflict';
