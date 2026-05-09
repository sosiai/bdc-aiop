-- ============================================================================
-- BDC-AIOP 核心测试数据初始化脚本
-- 创建时间: 2026-03-25
-- ============================================================================

BEGIN;

-- ============================================================================
-- 1. 区县表 (bdc_division)
-- ============================================================================
INSERT INTO bdc_division (division_code, division_name, parent_id, level, is_active, sort_order, created_at, updated_at) VALUES
('BJ', '北京市', NULL, 1, true, 1, NOW(), NOW()),
('HD', '海淀区', 1, 2, true, 1, NOW(), NOW()),
('CY', '朝阳区', 1, 2, true, 2, NOW(), NOW()),
('SJ', '石景山区', 1, 2, true, 3, NOW(), NOW()),
('FT', '通州区', 1, 2, true, 4, NOW(), NOW());

-- ============================================================================
-- 2. 用户表 (bdc_user)
-- ============================================================================
INSERT INTO bdc_user (id, username, hashed_password, real_name, email, phone, is_active, is_superuser, created_at, updated_at) VALUES
('a1111111-aaaa-aaaa-aaaa-111111111111', 'operator1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5cRy1p/eD.EFG', '操作员1', 'operator1@bdc-aiop.local', '13800000001', true, false, NOW(), NOW()),
('a2222222-aaaa-aaaa-aaaa-222222222222', 'operator2', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5cRy1p/eD.EFG', '操作员2', 'operator2@bdc-aiop.local', '13800000002', true, false, NOW(), NOW()),
('a3333333-aaaa-aaaa-aaaa-333333333333', 'auditor1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5cRy1p/eD.EFG', '审核员1', 'auditor1@bdc-aiop.local', '13800000003', true, false, NOW(), NOW()),
('a4444444-aaaa-aaaa-aaaa-444444444444', 'viewer1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5cRy1p/eD.EFG', '查看员1', 'viewer1@bdc-aiop.local', '13800000004', true, false, NOW(), NOW())
ON CONFLICT (username) DO NOTHING;

-- ============================================================================
-- 3. 角色表 (bdc_role)
-- ============================================================================
INSERT INTO bdc_role (role_code, role_name, description, is_system, created_at, updated_at) VALUES
('admin', '系统管理员', '系统管理员，拥有所有权限', true, NOW(), NOW()),
('data_editor', '数据编辑员', '负责OCR数据编辑和提交', false, NOW(), NOW()),
('data_auditor', '数据审核员', '负责审核OCR识别结果', false, NOW(), NOW()),
('archivist', '档案管理员', '负责档案管理和批次处理', false, NOW(), NOW()),
('viewer', '查看者', '仅可查看数据，无编辑权限', false, NOW(), NOW())
ON CONFLICT (role_code) DO NOTHING;

-- ============================================================================
-- 4. 权限表 (bdc_permission)
-- ============================================================================
INSERT INTO bdc_permission (perm_code, perm_name, resource_type, action, description, created_at, updated_at) VALUES
('ocr:template:create', '创建OCR模板', 'ocr', 'create', '创建新的OCR模板', NOW(), NOW()),
('ocr:template:read', '查看OCR模板', 'ocr', 'read', '查看OCR模板详情', NOW(), NOW()),
('ocr:template:update', '更新OCR模板', 'ocr', 'update', '修改OCR模板配置', NOW(), NOW()),
('ocr:task:create', '创建OCR任务', 'ocr', 'create', '创建OCR识别任务', NOW(), NOW()),
('ocr:task:read', '查看OCR任务', 'ocr', 'read', '查看任务列表和详情', NOW(), NOW()),
('ocr:result:read', '查看OCR结果', 'ocr', 'read', '查看OCR识别结果', NOW(), NOW()),
('ocr:result:edit', '编辑OCR结果', 'ocr', 'edit', '编辑OCR识别结果', NOW(), NOW()),
('ocr:result:audit', '审核OCR结果', 'ocr', 'audit', '审核OCR识别结果', NOW(), NOW()),
('ocr:review:audit', '审阅工作台', 'ocr', 'audit', '审阅OCR识别结果工作台', NOW(), NOW()),
('archive:batch:create', '创建档案批次', 'archive', 'create', '创建新的档案批次', NOW(), NOW()),
('archive:batch:read', '查看档案批次', 'archive', 'read', '查看批次列表和详情', NOW(), NOW()),
('user:create', '创建用户', 'user', 'create', '创建新用户', NOW(), NOW()),
('user:read', '查看用户', 'user', 'read', '查看用户列表', NOW(), NOW())
ON CONFLICT (perm_code) DO NOTHING;

-- ============================================================================
-- 5. 角色-权限关联表 (bdc_role_permission)
-- ============================================================================
DO $$
DECLARE
    admin_role_id INT;
BEGIN
    SELECT id INTO admin_role_id FROM bdc_role WHERE role_code = 'admin';
    INSERT INTO bdc_role_permission (role_id, permission_id, created_at)
    SELECT admin_role_id, id, NOW() FROM bdc_permission
    ON CONFLICT DO NOTHING;
END $$;

-- ============================================================================
-- 6. 用户-区县关联表 (bdc_user_division)
-- ============================================================================
INSERT INTO bdc_user_division (user_id, division_id, role_id, is_primary, created_at) VALUES
('a1111111-aaaa-aaaa-aaaa-111111111111', 2, 2, true, NOW()),
('a2222222-aaaa-aaaa-aaaa-222222222222', 3, 2, true, NOW()),
('a3333333-aaaa-aaaa-aaaa-333333333333', 2, 3, true, NOW()),
('a4444444-aaaa-aaaa-aaaa-444444444444', 2, 5, true, NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 7. 菜单表 (bdc_menu)
-- ============================================================================
INSERT INTO bdc_menu (name, code, path, component, icon, order_num, menu_type, parent_id, is_visible, is_cache, is_affix, description, created_at, updated_at) VALUES
('数据治理', 'data-governance', '/data-governance', NULL, 'Database', 1, 'directory', NULL, true, false, false, '数据治理模块', NOW(), NOW()),
('OCR管理', 'ocr', '/data-governance/ocr', NULL, 'Scanner', 1, 'directory', 1, true, false, false, 'OCR识别管理', NOW(), NOW()),
('档案管理', 'archive', '/data-governance/archive', NULL, 'FolderOpen', 2, 'directory', 1, true, false, false, '档案管理', NOW(), NOW()),
('模板管理', 'template', '/data-governance/template', NULL, 'FileText', 3, 'directory', 1, true, false, false, '模板配置', NOW(), NOW()),
('系统管理', 'system', '/system', NULL, 'Settings', 10, 'directory', NULL, true, false, true, '系统管理', NOW(), NOW()),
('任务列表', 'ocr-task-list', '/data-governance/ocr/tasks', NULL, NULL, 1, 'menu', 2, true, false, false, 'OCR任务列表', NOW(), NOW()),
('审阅工作台', 'ocr-review-workbench', '/data-governance/ocr/review-workbench', '/systems/data_governance/ocr/pages/ReviewWorkbenchPage', NULL, 2, 'menu', 2, true, false, false, 'OCR识别结果审阅工作台', NOW(), NOW()),
('批次列表', 'archive-batch-list', '/data-governance/archive/batches', NULL, NULL, 1, 'menu', 3, true, false, false, '档案批次列表', NOW(), NOW()),
('模板列表', 'template-list', '/data-governance/template', NULL, NULL, 1, 'menu', 4, true, false, false, '模板列表', NOW(), NOW()),
('用户管理', 'system-user', '/system/users', NULL, NULL, 1, 'menu', 5, true, false, false, '用户管理', NOW(), NOW())
ON CONFLICT (code) DO NOTHING;

-- ============================================================================
-- 8. 角色-菜单关联表 (bdc_role_menu)
-- ============================================================================
DO $$
DECLARE
    admin_role_id INT;
BEGIN
    SELECT id INTO admin_role_id FROM bdc_role WHERE role_code = 'admin';
    INSERT INTO bdc_role_menu (role_id, menu_id, created_at)
    SELECT admin_role_id, id, NOW() FROM bdc_menu
    ON CONFLICT DO NOTHING;
END $$;

-- ============================================================================
-- 9. 档案类型表 (bdc_archive_type)
-- ============================================================================
INSERT INTO bdc_archive_type (type_code, type_name, category, parent_code, match_keywords, match_logic, priority, sort_order, is_public, division_id, is_active, created_at, updated_at) VALUES
('MAINTENANCE_CONTRACT', '维修合同', '合同类', NULL, '["维修合同", "维修协议"]', 'any', 1, 1, true, NULL, true, NOW(), NOW()),
('SALES_CONTRACT', '买卖合同', '合同类', NULL, '["买卖合同", "销售合同"]', 'any', 2, 2, true, NULL, true, NOW(), NOW()),
('ID_CARD', '身份证', '证件类', NULL, '["身份证", "居民身份证"]', 'any', 3, 3, true, NULL, true, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 10. 业务字段表 (bdc_business_field)
-- ============================================================================
INSERT INTO bdc_business_field (field_code, field_name, field_type, field_category, description, validation_rule, example_value, is_enum, enum_values, enum_description, is_public, division_id, is_active, sort_order, created_at, updated_at) VALUES
('contract_no', '合同编号', 'text', '编号类', '合同的唯一编号', '^[A-Z0-9]{10,20}$', 'BDC20240300001', false, NULL, NULL, true, NULL, true, 1, NOW(), NOW()),
('contract_date', '合同日期', 'date', '时间类', '合同的签订日期', '^\d{4}-\d{2}-\d{2}$', '2024-03-15', false, NULL, NULL, true, NULL, true, 2, NOW(), NOW()),
('owner_name', '权利人姓名', 'text', '当事人信息', '不动产权利人姓名', NULL, '李四', false, NULL, NULL, true, NULL, true, 3, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 11. OCR模型配置表 (bdc_ocr_model)
-- ============================================================================
INSERT INTO bdc_ocr_model (model_name, provider, endpoint_url, request_headers, auth_type, auth_config, timeout_seconds, is_active, created_at, updated_at) VALUES
('glm-ocr-v1.0', 'glm-ocr', 'http://localhost:8002/api/v1/ocr', '{"Content-Type": "application/json"}', 'none', NULL, 120, true, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 12. OCR模板表 (bdc_ocr_template)
-- ============================================================================
INSERT INTO bdc_ocr_template (id, is_deleted, deleted_at, created_at, updated_at, name, archive_type, description, model_name, system_prompt, user_prompt, output_schema, status, current_version, created_by) VALUES
('e1111111-aaaa-aaaa-aaaa-111111111111', false, NULL, NOW(), NOW(), '维修合同OCR模板', 'MAINTENANCE_CONTRACT', '用于识别维修合同的关键字段', 'glm-ocr-v1.0', '你是一个专业的OCR文档识别助手...', '请识别这张维修合同图片...', '{"type": "object", "properties": {"contract_no": {"type": "string"}},"required": ["contract_no"]}', 'OFFICIAL', 1, '007d2705-794a-4bfb-9794-58339ae04498'),
('e2222222-aaaa-aaaa-aaaa-222222222222', false, NULL, NOW(), NOW(), '身份证OCR模板', 'ID_CARD', '用于识别二代身份证', 'glm-ocr-v1.0', '你是一个专业的身份证OCR识别助手...', '请识别这张身份证图片...', '{"type": "object", "properties": {"name": {"type": "string"}},"required": ["name"]}', 'OFFICIAL', 1, '007d2705-794a-4bfb-9794-58339ae04498')
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 13. 模板版本表 (bdc_template_version)
-- ============================================================================
INSERT INTO bdc_template_version (id, created_at, updated_at, template_id, version, change_type, change_description, is_active, system_prompt, user_prompt, output_schema) VALUES
('a1111111-aaaa-aaaa-aaaa-111111111111', NOW(), NOW(), 'e1111111-aaaa-aaaa-aaaa-111111111111', '1.0.0', 'MAJOR', '初始版本', true, '你是一个专业的OCR文档识别助手...', '请识别这张维修合同图片...', '{"type": "object", "properties": {"contract_no": {"type": "string"}},"required": ["contract_no"]}'),
('a2222222-aaaa-aaaa-aaaa-222222222222', NOW(), NOW(), 'e2222222-aaaa-aaaa-aaaa-222222222222', '1.0.0', 'MAJOR', '初始版本', true, '你是一个专业的身份证OCR识别助手...', '请识别这张身份证图片...', '{"type": "object", "properties": {"name": {"type": "string"}},"required": ["name"]}')
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 14. 模板字段配置表 (bdc_template_field)
-- ============================================================================
INSERT INTO bdc_template_field (id, created_at, updated_at, version_id, business_field_id, business_field_name, field_type, field_priority, archive_type_priority, description, enum_values) VALUES
('b1111111-aaaa-aaaa-aaaa-111111111111', NOW(), NOW(), 'a1111111-aaaa-aaaa-aaaa-111111111111', 'contract_no', '合同编号', 'text', 1, 1, '合同唯一编号', NULL),
('b1111112-aaaa-aaaa-aaaa-111111111112', NOW(), NOW(), 'a1111111-aaaa-aaaa-aaaa-111111111111', 'contract_date', '合同日期', 'date', 2, 1, '合同签订日期', NULL),
('b2222221-aaaa-aaaa-aaaa-222222222221', NOW(), NOW(), 'a2222222-aaaa-aaaa-aaaa-222222222222', 'owner_name', '权利人姓名', 'text', 1, 1, '身份证姓名', NULL)
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 15. OCR返回字段配置表 (bdc_ocr_return_field)
-- ============================================================================
INSERT INTO bdc_ocr_return_field (id, created_at, updated_at, template_field_id, label, json_key, priority) VALUES
('c1111111-aaaa-aaaa-aaaa-111111111111', NOW(), NOW(), 'b1111111-aaaa-aaaa-aaaa-111111111111', '合同编号', 'contract_no', 1),
('c1111112-aaaa-aaaa-aaaa-111111111112', NOW(), NOW(), 'b1111112-aaaa-aaaa-aaaa-111111111112', '合同日期', 'contract_date', 2),
('c2222221-aaaa-aaaa-aaaa-222222222221', NOW(), NOW(), 'b2222221-aaaa-aaaa-aaaa-222222222221', '姓名', 'name', 1)
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 16. 系统参数表 (bdc_system_param)
-- ============================================================================
INSERT INTO bdc_system_param (param_key, param_value, param_type, description, division_id, is_public, created_at, updated_at) VALUES
('ocr.max_retry_count', '3', 'NUMBER', 'OCR任务最大重试次数', NULL, true, NOW(), NOW()),
('ocr.timeout_seconds', '120', 'NUMBER', 'OCR任务超时时间（秒）', NULL, true, NOW(), NOW()),
('storage.minio.bucket', 'bdc-aiop-docs', 'STRING', 'MinIO存储桶名称', NULL, true, NOW(), NOW())
ON CONFLICT DO NOTHING;

COMMIT;

-- ============================================================================
-- 验证数据
-- ============================================================================
SELECT '区县表 (bdc_division)' as table_name, COUNT(*) as count FROM bdc_division
UNION ALL SELECT '用户表 (bdc_user)', COUNT(*) FROM bdc_user
UNION ALL SELECT '角色表 (bdc_role)', COUNT(*) FROM bdc_role
UNION ALL SELECT '权限表 (bdc_permission)', COUNT(*) FROM bdc_permission
UNION ALL SELECT '菜单表 (bdc_menu)', COUNT(*) FROM bdc_menu
UNION ALL SELECT '档案类型表 (bdc_archive_type)', COUNT(*) FROM bdc_archive_type
UNION ALL SELECT '业务字段表 (bdc_business_field)', COUNT(*) FROM bdc_business_field
UNION ALL SELECT 'OCR模型表 (bdc_ocr_model)', COUNT(*) FROM bdc_ocr_model
UNION ALL SELECT 'OCR模板表 (bdc_ocr_template)', COUNT(*) FROM bdc_ocr_template
UNION ALL SELECT '模板版本表 (bdc_template_version)', COUNT(*) FROM bdc_template_version
UNION ALL SELECT '系统参数表 (bdc_system_param)', COUNT(*) FROM bdc_system_param;
