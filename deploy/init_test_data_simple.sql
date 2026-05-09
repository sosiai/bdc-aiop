-- ============================================================================
-- BDC-AIOP 测试数据初始化脚本 (简化版 - 适配实际表结构)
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
('FT', '通州区', 1, 2, true, 4, NOW(), NOW()),
('CP', '昌平区', 1, 2, true, 5, NOW(), NOW());

-- ============================================================================
-- 2. 用户表 (bdc_user) - 添加更多测试用户
-- ============================================================================
INSERT INTO bdc_user (id, username, hashed_password, real_name, email, phone, is_active, is_superuser, created_at, updated_at) VALUES
('a1111111-1111-1111-1111-111111111111', 'operator1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5cRy1p/eD.EFG', '操作员1', 'operator1@bdc-aiop.local', '13800000001', true, false, NOW(), NOW()),
('a2222222-2222-2222-2222-222222222222', 'operator2', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5cRy1p/eD.EFG', '操作员2', 'operator2@bdc-aiop.local', '13800000002', true, false, NOW(), NOW()),
('a3333333-3333-3333-3333-333333333333', 'auditor1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5cRy1p/eD.EFG', '审核员1', 'auditor1@bdc-aiop.local', '13800000003', true, false, NOW(), NOW()),
('a4444444-4444-4444-4444-444444444444', 'viewer1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5cRy1p/eD.EFG', '查看员1', 'viewer1@bdc-aiop.local', '13800000004', true, false, NOW(), NOW())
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
('datasource:create', '创建数据源', 'datasource', 'create', '创建新的数据源配置', NOW(), NOW()),
('datasource:read', '查看数据源', 'datasource', 'read', '查看数据源列表', NOW(), NOW()),
('user:create', '创建用户', 'user', 'create', '创建新用户', NOW(), NOW()),
('user:read', '查看用户', 'user', 'read', '查看用户列表', NOW(), NOW()),
('system:config:read', '查看系统配置', 'system', 'read', '查看系统参数', NOW(), NOW())
ON CONFLICT (perm_code) DO NOTHING;

-- ============================================================================
-- 5. 角色-权限关联表 (bdc_role_permission)
-- ============================================================================
DO $$
DECLARE
    admin_role_id INT;
    editor_role_id INT;
    auditor_role_id INT;
BEGIN
    SELECT id INTO admin_role_id FROM bdc_role WHERE role_code = 'admin';
    SELECT id INTO editor_role_id FROM bdc_role WHERE role_code = 'data_editor';
    SELECT id INTO auditor_role_id FROM bdc_role WHERE role_code = 'data_auditor';

    -- admin 拥有所有权限
    INSERT INTO bdc_role_permission (role_id, permission_id, created_at)
    SELECT admin_role_id, id, NOW() FROM bdc_permission
    ON CONFLICT DO NOTHING;

    -- data_editor 拥有编辑权限
    INSERT INTO bdc_role_permission (role_id, permission_id, created_at)
    SELECT editor_role_id, id, NOW() FROM bdc_permission
    WHERE action IN ('create', 'read', 'update', 'edit')
    ON CONFLICT DO NOTHING;

    -- data_auditor 拥有审核权限
    INSERT INTO bdc_role_permission (role_id, permission_id, created_at)
    SELECT auditor_role_id, id, NOW() FROM bdc_permission
    WHERE action IN ('read', 'audit')
    ON CONFLICT DO NOTHING;
END $$;

-- ============================================================================
-- 6. 用户-区县关联表 (bdc_user_division)
-- ============================================================================
INSERT INTO bdc_user_division (user_id, division_id, role_id, is_primary, created_at) VALUES
('a1111111-1111-1111-1111-111111111111', 2, 2, true, NOW()),
('a2222222-2222-2222-2222-222222222222', 3, 2, true, NOW()),
('a3333333-3333-3333-3333-333333333333', 2, 3, true, NOW()),
('a4444444-4444-4444-4444-444444444444', 2, 5, true, NOW())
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
('新建任务', 'ocr-task-create', '/data-governance/ocr/tasks/new', NULL, NULL, 2, 'menu', 2, true, false, false, '创建OCR任务', NOW(), NOW()),
('批次列表', 'archive-batch-list', '/data-governance/archive/batches', NULL, NULL, 1, 'menu', 3, true, false, false, '档案批次列表', NOW(), NOW()),
('模板列表', 'template-list', '/data-governance/template', NULL, NULL, 1, 'menu', 4, true, false, false, '模板列表', NOW(), NOW()),
('模板验证', 'template-validation', '/data-governance/template/validation', NULL, NULL, 2, 'menu', 4, true, false, false, '模板验证', NOW(), NOW()),
('用户管理', 'system-user', '/system/users', NULL, NULL, 1, 'menu', 5, true, false, false, '用户管理', NOW(), NOW()),
('角色管理', 'system-role', '/system/roles', NULL, NULL, 2, 'menu', 5, true, false, false, '角色管理', NOW(), NOW())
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
('MORTGAGE_CONTRACT', '抵押合同', '合同类', NULL, '["抵押合同", "抵押协议"]', 'any', 3, 3, true, NULL, true, NOW(), NOW()),
('PROPERTY_CERTIFICATE', '房产证', '权证类', NULL, '["房产证", "不动产权证"]', 'any', 4, 4, true, NULL, true, NOW(), NOW()),
('ID_CARD', '身份证', '证件类', NULL, '["身份证", "居民身份证"]', 'any', 5, 5, true, NULL, true, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 10. 业务字段表 (bdc_business_field)
-- ============================================================================
INSERT INTO bdc_business_field (field_code, field_name, field_type, field_category, description, validation_rule, example_value, is_enum, enum_values, enum_description, is_public, division_id, is_active, sort_order, created_at, updated_at) VALUES
('contract_no', '合同编号', 'text', '编号类', '合同的唯一编号', '^[A-Z0-9]{10,20}$', 'BDC20240300001', false, NULL, NULL, true, NULL, true, 1, NOW(), NOW()),
('contract_date', '合同日期', 'date', '时间类', '合同的签订日期', '^\d{4}-\d{2}-\d{2}$', '2024-03-15', false, NULL, NULL, true, NULL, true, 2, NOW(), NOW()),
('contract_amount', '合同金额', 'number', '金额类', '合同的金额', '^\d+(\.\d{2})?$', '500000.00', false, NULL, NULL, true, NULL, true, 3, NOW(), NOW()),
('property_address', '不动产地址', 'text', '地址类', '不动产的详细地址', NULL, '北京市海淀区中关村大街1号', false, NULL, NULL, true, NULL, true, 4, NOW(), NOW()),
('owner_name', '权利人姓名', 'text', '当事人信息', '不动产权利人姓名', NULL, '李四', false, NULL, NULL, true, NULL, true, 10, NOW(), NOW()),
('id_card_no', '身份证号', 'text', '当事人信息', '身份证号码', '^[1-9]\d{5}(18|19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]$', '110101199001011234', false, NULL, NULL, true, NULL, true, 11, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 11. OCR模型配置表 (bdc_ocr_model)
-- ============================================================================
INSERT INTO bdc_ocr_model (model_name, provider, endpoint_url, request_headers, auth_type, auth_config, timeout_seconds, is_active, created_at, updated_at) VALUES
('glm-ocr-v1.0', 'glm-ocr', 'http://localhost:8002/api/v1/ocr', '{"Content-Type": "application/json"}', 'none', NULL, 120, true, NOW(), NOW()),
('paddleocr-vl1.5', 'paddleocr', 'http://localhost:8002/api/v1/ocr', '{"Content-Type": "application/json"}', 'none', NULL, 90, true, NOW(), NOW()),
('ceyuan-ocr-v1.0', 'ceyuan', 'http://localhost:8002/api/v1/ocr', '{"Content-Type": "application/json"}', 'none', NULL, 120, true, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 12. 提示词模板表 (bdc_prompt_template)
-- ============================================================================
INSERT INTO bdc_prompt_template (template_name, template_type, content, archive_type, is_public, division_id, is_active, created_at, updated_at) VALUES
('OCR合同模板-系统提示词', 'system', '你是一个专业的OCR文档识别助手...', 'MAINTENANCE_CONTRACT', true, NULL, true, NOW(), NOW()),
('OCR身份证模板-系统提示词', 'system', '你是一个专业的身份证OCR识别助手...', 'ID_CARD', true, NULL, true, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 13. OCR模板表 (bdc_ocr_template)
-- ============================================================================
INSERT INTO bdc_ocr_template (id, is_deleted, deleted_at, created_at, updated_at, name, archive_type, description, model_name, system_prompt, user_prompt, output_schema, status, current_version, created_by) VALUES
('e1111111-1111-1111-1111-111111111111', false, NULL, NOW(), NOW(), '维修合同OCR模板', 'MAINTENANCE_CONTRACT', '用于识别维修合同的关键字段', 'glm-ocr-v1.0', '你是一个专业的OCR文档识别助手...', '请识别这张维修合同图片...', '{"type": "object", "properties": {"contract_no": {"type": "string"}},"required": ["contract_no"]}', 'OFFICIAL', 1, '007d2705-794a-4bfb-9794-58339ae04498'),
('e2222222-2222-2222-2222-222222222222', false, NULL, NOW(), NOW(), '身份证OCR模板', 'ID_CARD', '用于识别二代身份证', 'glm-ocr-v1.0', '你是一个专业的身份证OCR识别助手...', '请识别这张身份证图片...', '{"type": "object", "properties": {"name": {"type": "string"}},"required": ["name"]}', 'OFFICIAL', 1, '007d2705-794a-4bfb-9794-58339ae04498'),
('e3333333-3333-3333-3333-333333333333', false, NULL, NOW(), NOW(), '房产证OCR模板', 'PROPERTY_CERTIFICATE', '用于识别不动产权证', 'glm-ocr-v1.0', '你是一个专业的权证OCR识别助手...', '请识别这张房产证图片...', '{"type": "object", "properties": {"owner_name": {"type": "string"}},"required": ["owner_name"]}', 'DRAFT', 1, 'a1111111-1111-1111-1111-111111111111')
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 14. 模板版本表 (bdc_template_version)
-- ============================================================================
INSERT INTO bdc_template_version (id, created_at, updated_at, template_id, version, change_type, change_description, is_active, system_prompt, user_prompt, output_schema) VALUES
('a1111111-1111-1111-1111-111111111111', NOW(), NOW(), 'e1111111-1111-1111-1111-111111111111', '1.0.0', 'MAJOR', '初始版本', true, '你是一个专业的OCR文档识别助手...', '请识别这张维修合同图片...', '{"type": "object", "properties": {"contract_no": {"type": "string"}},"required": ["contract_no"]}'),
('a2222222-2222-2222-2222-222222222222', NOW(), NOW(), 'e2222222-2222-2222-2222-222222222222', '1.0.0', 'MAJOR', '初始版本', true, '你是一个专业的身份证OCR识别助手...', '请识别这张身份证图片...', '{"type": "object", "properties": {"name": {"type": "string"}},"required": ["name"]}')
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 15. 模板字段配置表 (bdc_template_field)
-- ============================================================================
INSERT INTO bdc_template_field (id, created_at, updated_at, version_id, business_field_id, business_field_name, field_type, field_priority, archive_type_priority, description, enum_values) VALUES
('b1111111-1111-1111-1111-111111111111', NOW(), NOW(), 'a1111111-1111-1111-1111-111111111111', 'contract_no', '合同编号', 'text', 1, 1, '合同唯一编号', NULL),
('b1111112-1111-1111-1111-111111111112', NOW(), NOW(), 'a1111111-1111-1111-1111-111111111111', 'contract_date', '合同日期', 'date', 2, 1, '合同签订日期', NULL),
('b1111113-1111-1111-1111-111111111113', NOW(), NOW(), 'a1111111-1111-1111-1111-111111111111', 'contract_amount', '合同金额', 'number', 3, 2, '合同金额', NULL),
('b2222221-2222-2222-2222-222222222221', NOW(), NOW(), 'a2222222-2222-2222-2222-222222222222', 'owner_name', '权利人姓名', 'text', 1, 1, '身份证姓名', NULL),
('b2222222-2222-2222-2222-222222222222', NOW(), NOW(), 'a2222222-2222-2222-2222-222222222222', 'id_card_no', '身份证号', 'text', 2, 1, '身份证号码', NULL)
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 16. OCR返回字段配置表 (bdc_ocr_return_field)
-- ============================================================================
INSERT INTO bdc_ocr_return_field (id, created_at, updated_at, template_field_id, label, json_key, priority) VALUES
('c1111111-1111-1111-1111-111111111111', NOW(), NOW(), 'b1111111-1111-1111-1111-111111111111', '合同编号', 'contract_no', 1),
('c1111112-1111-1111-1111-111111111112', NOW(), NOW(), 'b1111112-1111-1111-1111-111111111112', '合同日期', 'contract_date', 2),
('c2222221-2222-2222-2222-222222222221', NOW(), NOW(), 'b2222221-2222-2222-2222-222222222221', '姓名', 'name', 1),
('c2222222-2222-2222-2222-222222222222', NOW(), NOW(), 'b2222222-2222-2222-2222-222222222222', '身份证号', 'id_card_no', 2)
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 17. 档案批次表 (bdc_archive_batch)
-- ============================================================================
INSERT INTO bdc_archive_batch (id, batch_no, batch_name, division_id, data_source_id, data_source_sql_id, source_type, archive_type, query_conditions, total_count, status, created_by, created_at, updated_at) VALUES
(1, 'BATCH2024001', '2024年第一批维修合同数据', 2, NULL, NULL, '1100', 'MAINTENANCE_CONTRACT', '{"year": 2024}', 150, 'COMPLETED', 1, NOW(), NOW()),
(2, 'BATCH2024002', '2024年第二批买卖合同数据', 2, NULL, NULL, '1100', 'SALES_CONTRACT', '{"year": 2024}', 89, 'PROCESSING', 1, NOW(), NOW()),
(3, 'BATCH2024003', '朝阳区身份证数据', 3, NULL, NULL, '2020', 'ID_CARD', '{"status": "valid"}', 230, 'PENDING', 1, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 18. 档案表 (bdc_archive)
-- ============================================================================
INSERT INTO bdc_archive (business_id, business_type, division_id, archive_type, batch_id, archive_code, archive_title, datasource, page_count, has_file, file_status, source_data, created_at, updated_at) VALUES
('BUS2024001001', 'MAINTENANCE', 2, 'MAINTENANCE_CONTRACT', 1, 'ARCH2024001001', '2024年维修合同001号', '1100', 5, true, 'COMPLETED', '{"contract_no": "BDC20240300001"}', NOW(), NOW()),
('BUS2024001002', 'MAINTENANCE', 2, 'MAINTENANCE_CONTRACT', 1, 'ARCH2024001002', '2024年维修合同002号', '1100', 3, true, 'COMPLETED', '{"contract_no": "BDC20240300002"}', NOW(), NOW()),
('BUS2024001003', 'MAINTENANCE', 2, 'MAINTENANCE_CONTRACT', 1, 'ARCH2024001003', '2024年维修合同003号', '1100', 4, true, 'PROCESSING', '{"contract_no": "BDC20240300003"}', NOW(), NOW()),
('ID20240001', 'ID_CARD', 3, 'ID_CARD', 3, 'ID20240001', '身份证001', '2020', 1, true, 'COMPLETED', '{"name": "张三"}', NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 19. 档案文件表 (bdc_archive_file)
-- ============================================================================
INSERT INTO bdc_archive_file (archive_id, file_uuid, file_name, file_path, file_size, file_type, page_number, width, height, dpi, is_preprocessed, preprocess_params, storage_location, created_at, updated_at) VALUES
(1, 'file-uuid-001', '合同001_第1页.jpg', '/archive/2024/03/001_1.jpg', 1024000, 'jpg', 1, 2480, 3508, 300, true, '{"rotate": 0}', 'minio', NOW(), NOW()),
(1, 'file-uuid-002', '合同001_第2页.jpg', '/archive/2024/03/001_2.jpg', 980000, 'jpg', 2, 2480, 3508, 300, true, '{"rotate": 0}', 'minio', NOW(), NOW()),
(2, 'file-uuid-003', '合同002_第1页.jpg', '/archive/2024/03/002_1.jpg', 1050000, 'jpg', 1, 2480, 3508, 300, true, '{"rotate": 0}', 'minio', NOW(), NOW()),
(4, 'file-uuid-004', '身份证001.jpg', '/archive/2024/03/id_001.jpg', 520000, 'jpg', 1, 2480, 3508, 300, true, '{"rotate": 0}', 'minio', NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 20. OCR任务表 (bdc_ocr_task)
-- ============================================================================
INSERT INTO bdc_ocr_task (id, is_deleted, deleted_at, created_at, updated_at, task_type, priority, template_id, batch_id, description, status, total_count, completed_count, failed_count, progress, created_by, started_at, completed_at) VALUES
('f1111111-1111-1111-1111-111111111111', false, NULL, NOW(), NOW(), 'BATCH', 'normal', 'e1111111-1111-1111-1111-111111111111', NULL, '2024年第一批OCR识别任务', 'COMPLETED', 3, 2, 0, 100, '007d2705-794a-4bfb-9794-58339ae04498', NOW(), NOW()),
('f2222222-2222-2222-2222-222222222222', false, NULL, NOW(), NOW(), 'BATCH', 'normal', NULL, NULL, '2024年第二批OCR识别任务', 'PROCESSING', 1, 0, 0, 0, '007d2705-794a-4bfb-9794-58339ae04498', NULL, NULL),
('f3333333-3333-3333-3333-333333333333', false, NULL, NOW(), NOW(), 'VALIDATION', 'high', 'e2222222-2222-2222-2222-222222222222', NULL, '身份证OCR识别', 'COMPLETED', 1, 1, 0, 100, '007d2705-794a-4bfb-9794-58339ae04498', NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 21. OCR子任务表 (bdc_ocr_subtask)
-- ============================================================================
INSERT INTO bdc_ocr_subtask (id, is_deleted, deleted_at, created_at, updated_at, task_id, archive_id, template_version_id, status, retry_count, error_message, queue_name, message_id, processing_time_ms, started_at, completed_at) VALUES
('11111111-1111-1111-1111-111111111111', false, NULL, NOW(), NOW(), 'f1111111-1111-1111-1111-111111111111', 1, 'a1111111-1111-1111-1111-111111111111', 'COMPLETED', 0, NULL, 'ocr.priority.normal', 'msg-001', 5000, NOW(), NOW()),
('11111112-1111-1111-1111-111111111112', false, NULL, NOW(), NOW(), 'f1111111-1111-1111-1111-111111111111', 2, 'a1111111-1111-1111-1111-111111111111', 'COMPLETED', 0, NULL, 'ocr.priority.normal', 'msg-002', 3500, NOW(), NOW()),
('11111113-1111-1111-1111-111111111113', false, NULL, NOW(), NOW(), 'f1111111-1111-1111-1111-111111111111', 3, 'a1111111-1111-1111-1111-111111111111', 'PROCESSING', 0, NULL, 'ocr.priority.normal', 'msg-003', NULL, NOW(), NULL),
('33333333-3333-3333-3333-333333333333', false, NULL, NOW(), NOW(), 'f3333333-3333-3333-3333-333333333333', 4, 'a2222222-2222-2222-2222-222222222222', 'COMPLETED', 0, NULL, 'ocr.priority.high', 'msg-004', 2800, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 22. OCR结果表 (bdc_ocr_result)
-- ============================================================================
INSERT INTO bdc_ocr_result (subtask_id, business_id, business_type, division_id, archive_id, archive_type, archive_file_uuids, archive_code, template_version_id, ocr_result_json, field_name, field_value, field_source, field_priority, field_bbox, field_page, audit_status, is_synced, version, created_at, updated_at) VALUES
('11111111-1111-1111-1111-111111111111', 'BUS2024001001', 'MAINTENANCE', 2, 1, 'MAINTENANCE_CONTRACT', 'file-uuid-001,file-uuid-002', 'ARCH2024001001', 'a1111111-1111-1111-1111-111111111111', '{"raw_text": "合同编号: BDC20240300001"}', 'contract_no', 'BDC20240300001', 'contract_no', 1, '{"x": 0.1, "y": 0.2, "width": 0.3, "height": 0.05, "page": 1}', 1, 'APPROVED', true, 1, NOW(), NOW()),
('11111111-1111-1111-1111-111111111111', 'BUS2024001001', 'MAINTENANCE', 2, 1, 'MAINTENANCE_CONTRACT', 'file-uuid-001,file-uuid-002', 'ARCH2024001001', 'a1111111-1111-1111-1111-111111111111', '{"raw_text": "签订日期: 2024-03-15"}', 'contract_date', '2024-03-15', 'contract_date', 2, '{"x": 0.1, "y": 0.3, "width": 0.2, "height": 0.05, "page": 1}', 1, 'APPROVED', true, 1, NOW(), NOW()),
('33333333-3333-3333-3333-333333333333', 'ID20240001', 'ID_CARD', 3, 4, 'ID_CARD', 'file-uuid-004', 'ID20240001', 'a2222222-2222-2222-2222-222222222222', '{"raw_text": "姓名: 张三"}', 'owner_name', '张三', 'owner_name', 1, '{"x": 0.2, "y": 0.15, "width": 0.15, "height": 0.04, "page": 1}', 1, 'APPROVED', true, 1, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 23. 模板验证记录表 (bdc_template_validation)
-- ============================================================================
INSERT INTO bdc_template_validation (id, is_deleted, deleted_at, created_at, updated_at, template_id, archive_id, task_id, status, progress, ocr_result_json, satisfaction_rating, satisfaction_feedback, validated_by) VALUES
('d1111111-1111-1111-1111-111111111111', false, NULL, NOW(), NOW(), 'e1111111-1111-1111-1111-111111111111', 1, 'f1111111-1111-1111-1111-111111111111', 'SUCCESS', 100, '{"contract_no": "BDC20240300001"}', 'SATISFIED', '识别效果良好', 'a3333333-3333-3333-3333-333333333333'),
('d2222222-2222-2222-2222-222222222222', false, NULL, NOW(), NOW(), 'e2222222-2222-2222-2222-222222222222', 4, 'f3333333-3333-3333-3333-333333333333', 'SUCCESS', 100, '{"name": "张三"}', 'SATISFIED', '身份证识别准确', 'a3333333-3333-3333-3333-333333333333')
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 24. 系统参数表 (bdc_system_param)
-- ============================================================================
INSERT INTO bdc_system_param (param_key, param_value, param_type, description, division_id, is_public, created_at, updated_at) VALUES
('ocr.max_retry_count', '3', 'NUMBER', 'OCR任务最大重试次数', NULL, true, NOW(), NOW()),
('ocr.timeout_seconds', '120', 'NUMBER', 'OCR任务超时时间（秒）', NULL, true, NOW(), NOW()),
('ocr.queue.priority.high', 'ocr.priority.high', 'STRING', '高优先级队列名称', NULL, true, NOW(), NOW()),
('storage.minio.bucket', 'bdc-aiop-docs', 'STRING', 'MinIO存储桶名称', NULL, true, NOW(), NOW()),
('session.token_expire_minutes', '480', 'NUMBER', '会话Token过期时间（分钟）', NULL, true, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 25. 接口配置表 (bdc_interface_config)
-- ============================================================================
INSERT INTO bdc_interface_config (interface_code, interface_name, interface_type, endpoint_url, request_method, request_headers, auth_type, auth_config, timeout_seconds, retry_count, is_active, created_at, updated_at) VALUES
('ocr-api', 'OCR识别接口', 'ocr', 'http://localhost:8000/api/v1/ocr/recognize', 'POST', '{"Content-Type": "application/json"}', 'api_key', '{"key": "dev-api-key"}', 120, 3, true, NOW(), NOW()),
('archive-api', '档案查询接口', 'archive', 'http://localhost:8000/api/v1/archive/query', 'POST', '{"Content-Type": "application/json"}', 'bearer', NULL, 30, 2, true, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 26. 操作日志表 (bdc_audit_log)
-- ============================================================================
INSERT INTO bdc_audit_log (user_id, division_id, operation, resource_type, resource_id, request_url, request_method, request_params, response_status, error_message, ip_address, user_agent, duration_ms, created_at) VALUES
(1, 2, 'LOGIN', 'session', NULL, '/api/v1/auth/login', 'POST', '{"username": "admin"}', 200, NULL, '127.0.0.1', 'Postman/7.0', 150, NOW()),
(1, 2, 'CREATE', 'ocr_task', NULL, '/api/v1/ocr/tasks', 'POST', '{"template_id": "e1111111-1111-1111-1111-111111111111"}', 201, NULL, '127.0.0.1', 'Postman/7.0', 320, NOW())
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
UNION ALL SELECT '档案批次表 (bdc_archive_batch)', COUNT(*) FROM bdc_archive_batch
UNION ALL SELECT '档案表 (bdc_archive)', COUNT(*) FROM bdc_archive
UNION ALL SELECT 'OCR任务表 (bdc_ocr_task)', COUNT(*) FROM bdc_ocr_task
UNION ALL SELECT 'OCR子任务表 (bdc_ocr_subtask)', COUNT(*) FROM bdc_ocr_subtask
UNION ALL SELECT 'OCR结果表 (bdc_ocr_result)', COUNT(*) FROM bdc_ocr_result
UNION ALL SELECT '模板验证表 (bdc_template_validation)', COUNT(*) FROM bdc_template_validation
UNION ALL SELECT '系统参数表 (bdc_system_param)', COUNT(*) FROM bdc_system_param
UNION ALL SELECT '操作日志表 (bdc_audit_log)', COUNT(*) FROM bdc_audit_log;
