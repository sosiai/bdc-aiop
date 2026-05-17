-- ============================================================================
-- BDC-AIOP 测试数据初始化脚本
-- 创建时间: 2026-03-25
-- 说明: 为所有表插入测试数据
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
('CP', '昌平区', 1, 2, true, 5, NOW(), NOW()),
('FS', '房山区', 1, 2, true, 6, NOW(), NOW()),
('DX', '大兴区', 1, 2, true, 7, NOW(), NOW()),
('MY', '密云区', 1, 2, true, 8, NOW(), NOW()),
('HR', '怀柔区', 1, 2, true, 9, NOW(), NOW());

-- ============================================================================
-- 2. 用户表 (bdc_user) - 已存在2个用户，添加更多测试用户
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
-- OCR 相关权限
('ocr:template:create', '创建OCR模板', 'ocr', 'create', '创建新的OCR模板', NOW(), NOW()),
('ocr:template:read', '查看OCR模板', 'ocr', 'read', '查看OCR模板详情', NOW(), NOW()),
('ocr:template:update', '更新OCR模板', 'ocr', 'update', '修改OCR模板配置', NOW(), NOW()),
('ocr:template:delete', '删除OCR模板', 'ocr', 'delete', '删除OCR模板', NOW(), NOW()),
('ocr:template:validate', '验证OCR模板', 'ocr', 'validate', '提交模板进行验证', NOW(), NOW()),
('ocr:task:create', '创建OCR任务', 'ocr', 'create', '创建OCR识别任务', NOW(), NOW()),
('ocr:task:read', '查看OCR任务', 'ocr', 'read', '查看任务列表和详情', NOW(), NOW()),
('ocr:task:cancel', '取消OCR任务', 'ocr', 'cancel', '取消进行中的任务', NOW(), NOW()),
('ocr:result:read', '查看OCR结果', 'ocr', 'read', '查看OCR识别结果', NOW(), NOW()),
('ocr:review:audit', '审阅工作台', 'ocr', 'audit', '审阅OCR识别结果工作台', NOW(), NOW()),
('ocr:result:edit', '编辑OCR结果', 'ocr', 'edit', '编辑OCR识别结果', NOW(), NOW()),
('ocr:result:audit', '审核OCR结果', 'ocr', 'audit', '审核OCR识别结果', NOW(), NOW()),

-- 档案相关权限
('archive:batch:create', '创建档案批次', 'archive', 'create', '创建新的档案批次', NOW(), NOW()),
('archive:batch:read', '查看档案批次', 'archive', 'read', '查看批次列表和详情', NOW(), NOW()),
('archive:batch:update', '更新档案批次', 'archive', 'update', '修改批次配置', NOW(), NOW()),
('archive:batch:delete', '删除档案批次', 'archive', 'delete', '删除档案批次', NOW(), NOW()),
('archive:batch:execute', '执行档案批次', 'archive', 'execute', '执行档案批次处理', NOW(), NOW()),
('archive:file:read', '查看档案文件', 'archive', 'read', '查看档案文件', NOW(), NOW()),
('archive:file:upload', '上传档案文件', 'archive', 'upload', '上传档案文件', NOW(), NOW()),

-- 数据源相关权限
('datasource:create', '创建数据源', 'datasource', 'create', '创建新的数据源配置', NOW(), NOW()),
('datasource:read', '查看数据源', 'datasource', 'read', '查看数据源列表', NOW(), NOW()),
('datasource:update', '更新数据源', 'datasource', 'update', '修改数据源配置', NOW(), NOW()),
('datasource:delete', '删除数据源', 'datasource', 'delete', '删除数据源', NOW(), NOW()),
('datasource:test', '测试数据源', 'datasource', 'test', '测试数据源连接', NOW(), NOW()),

-- 模板相关权限
('template:field:create', '创建模板字段', 'template', 'create', '创建模板字段配置', NOW(), NOW()),
('template:field:read', '查看模板字段', 'template', 'read', '查看模板字段', NOW(), NOW()),
('template:field:update', '更新模板字段', 'template', 'update', '更新模板字段', NOW(), NOW()),
('template:field:delete', '删除模板字段', 'template', 'delete', '删除模板字段', NOW(), NOW()),

-- 业务字段相关权限
('businessfield:create', '创建业务字段', 'businessfield', 'create', '创建业务字段定义', NOW(), NOW()),
('businessfield:read', '查看业务字段', 'businessfield', 'read', '查看业务字段列表', NOW(), NOW()),
('businessfield:update', '更新业务字段', 'businessfield', 'update', '修改业务字段', NOW(), NOW()),
('businessfield:delete', '删除业务字段', 'businessfield', 'delete', '删除业务字段', NOW(), NOW()),

-- 用户权限管理
('user:create', '创建用户', 'user', 'create', '创建新用户', NOW(), NOW()),
('user:read', '查看用户', 'user', 'read', '查看用户列表', NOW(), NOW()),
('user:update', '更新用户', 'user', 'update', '修改用户信息', NOW(), NOW()),
('user:delete', '删除用户', 'user', 'delete', '删除用户', NOW(), NOW()),

-- 角色权限管理
('role:create', '创建角色', 'role', 'create', '创建新角色', NOW(), NOW()),
('role:read', '查看角色', 'role', 'read', '查看角色列表', NOW(), NOW()),
('role:update', '更新角色', 'role', 'update', '修改角色权限', NOW(), NOW()),
('role:delete', '删除角色', 'role', 'delete', '删除角色', NOW(), NOW()),

-- 系统配置
('system:config:read', '查看系统配置', 'system', 'read', '查看系统参数', NOW(), NOW()),
('system:config:update', '更新系统配置', 'system', 'update', '修改系统参数', NOW(), NOW()),
('system:log:read', '查看操作日志', 'system', 'read', '查看操作审计日志', NOW(), NOW())
ON CONFLICT (perm_code) DO NOTHING;

-- ============================================================================
-- 5. 角色-权限关联表 (bdc_role_permission)
-- ============================================================================
-- 获取角色ID
DO $$
DECLARE
    admin_role_id INT;
    editor_role_id INT;
    auditor_role_id INT;
    archivist_role_id INT;
    viewer_role_id INT;
BEGIN
    SELECT id INTO admin_role_id FROM bdc_role WHERE role_code = 'admin';
    SELECT id INTO editor_role_id FROM bdc_role WHERE role_code = 'data_editor';
    SELECT id INTO auditor_role_id FROM bdc_role WHERE role_code = 'data_auditor';
    SELECT id INTO archivist_role_id FROM bdc_role WHERE role_code = 'archivist';
    SELECT id INTO viewer_role_id FROM bdc_role WHERE role_code = 'viewer';

    -- admin 拥有所有权限
    INSERT INTO bdc_role_permission (role_id, permission_id, created_at)
    SELECT admin_role_id, id, NOW() FROM bdc_permission
    ON CONFLICT DO NOTHING;

    -- data_editor 拥有OCR和模板编辑权限
    INSERT INTO bdc_role_permission (role_id, permission_id, created_at)
    SELECT editor_role_id, id, NOW() FROM bdc_permission
    WHERE perm_code LIKE 'ocr:%' AND (action IN ('create', 'read', 'update', 'edit'))
       OR perm_code LIKE 'template:%' AND action IN ('create', 'read', 'update')
       OR perm_code LIKE 'businessfield:%' AND action IN ('create', 'read', 'update')
    ON CONFLICT DO NOTHING;

    -- data_auditor 拥有审核权限
    INSERT INTO bdc_role_permission (role_id, permission_id, created_at)
    SELECT auditor_role_id, id, NOW() FROM bdc_permission
    WHERE perm_code LIKE 'ocr:%' AND action IN ('read', 'audit')
       OR perm_code LIKE 'template:%' AND action = 'read'
    ON CONFLICT DO NOTHING;

    -- archivist 拥有档案管理权限
    INSERT INTO bdc_role_permission (role_id, permission_id, created_at)
    SELECT archivist_role_id, id, NOW() FROM bdc_permission
    WHERE perm_code LIKE 'archive:%'
       OR perm_code LIKE 'datasource:%'
    ON CONFLICT DO NOTHING;

    -- viewer 仅查看权限
    INSERT INTO bdc_role_permission (role_id, permission_id, created_at)
    SELECT viewer_role_id, id, NOW() FROM bdc_permission
    WHERE action = 'read'
    ON CONFLICT DO NOTHING;
END $$;

-- ============================================================================
-- 6. 用户-区县关联表 (bdc_user_division)
-- ============================================================================
INSERT INTO bdc_user_division (user_id, division_id, role_id, is_primary, created_at) VALUES
('a1111111-1111-1111-1111-111111111111', 2, 2, true, NOW()),  -- 操作员1 -> 海淀区
('a2222222-2222-2222-2222-222222222222', 3, 2, true, NOW()),  -- 操作员2 -> 朝阳区
('a3333333-3333-3333-3333-333333333333', 2, 3, true, NOW()),  -- 审核员1 -> 海淀区
('a4444444-4444-4444-4444-444444444444', 2, 5, true, NOW())  -- 查看员1 -> 海淀区
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 7. 菜单表 (bdc_menu)
-- ============================================================================
INSERT INTO bdc_menu (name, code, path, component, icon, order_num, menu_type, parent_id, is_visible, is_cache, is_affix, description, created_at, updated_at) VALUES
-- 一级菜单
('数据治理', 'data-governance', '/data-governance', NULL, 'Database', 1, 'directory', NULL, true, false, false, '数据治理模块', NOW(), NOW()),
('OCR管理', 'ocr', '/data-governance/ocr', NULL, 'Scanner', 1, 'directory', 1, true, false, false, 'OCR识别管理', NOW(), NOW()),
('档案管理', 'archive', '/data-governance/archive', NULL, 'FolderOpen', 2, 'directory', 1, true, false, false, '档案管理', NOW(), NOW()),
('模板管理', 'template', '/data-governance/template', NULL, 'FileText', 3, 'directory', 1, true, false, false, '模板配置', NOW(), NOW()),
('系统管理', 'system', '/system', NULL, 'Settings', 10, 'directory', NULL, true, false, true, '系统管理', NOW(), NOW()),

-- OCR子菜单
('任务列表', 'ocr-task-list', '/data-governance/ocr/tasks', '/systems/data_governance/ocr/pages/TaskListPage', NULL, 1, 'menu', 2, true, false, false, 'OCR任务列表', NOW(), NOW()),
('审阅工作台', 'ocr-review-workbench', '/data-governance/ocr/review-workbench', '/systems/data_governance/ocr/pages/ReviewWorkbenchPage', NULL, 2, 'menu', 2, true, false, false, 'OCR识别结果审阅工作台', NOW(), NOW()),
('新建任务', 'ocr-task-create', '/data-governance/ocr/tasks/new', '/systems/data_governance/ocr/pages/TaskCreatePage', NULL, 2, 'menu', 2, true, false, false, '创建OCR任务', NOW(), NOW()),
('识别结果', 'ocr-result', '/data-governance/ocr/results', '/systems/data_governance/ocr/pages/ResultListPage', NULL, 3, 'menu', 2, true, false, false, '识别结果', NOW(), NOW()),

-- 档案子菜单
('批次列表', 'archive-batch-list', '/data-governance/archive/batches', '/systems/data_governance/archive/pages/BatchListPage', NULL, 1, 'menu', 3, true, false, false, '档案批次列表', NOW(), NOW()),
('新建批次', 'archive-batch-create', '/data-governance/archive/batches/new', '/systems/data_governance/archive/pages/BatchCreatePage', NULL, 2, 'menu', 3, true, false, false, '创建档案批次', NOW(), NOW()),

-- 模板子菜单
('模板列表', 'template-list', '/data-governance/template', '/systems/data_governance/template/pages/TemplateListPage', NULL, 1, 'menu', 4, true, false, false, '模板列表', NOW(), NOW()),
('模板验证', 'template-validation', '/data-governance/template/validation', '/systems/data_governance/template/pages/TemplateValidationPage', NULL, 2, 'menu', 4, true, false, false, '模板验证', NOW(), NOW()),
('字段配置', 'template-field', '/data-governance/template/fields', '/systems/data_governance/template/pages/FieldConfigPage', NULL, 3, 'menu', 4, true, false, false, '字段配置', NOW(), NOW()),

-- 系统管理子菜单
('用户管理', 'system-user', '/system/users', '/pages/SystemUserPage', NULL, 1, 'menu', 5, true, false, false, '用户管理', NOW(), NOW()),
('角色管理', 'system-role', '/system/roles', '/pages/SystemRolePage', NULL, 2, 'menu', 5, true, false, false, '角色管理', NOW(), NOW()),
('菜单管理', 'system-menu', '/system/menus', '/pages/SystemMenuPage', NULL, 3, 'menu', 5, true, false, false, '菜单管理', NOW(), NOW()),
('数据源管理', 'system-datasource', '/system/datasources', '/pages/SystemDatasourcePage', NULL, 4, 'menu', 5, true, false, false, '数据源管理', NOW(), NOW()),
('操作日志', 'system-log', '/system/logs', '/pages/SystemLogPage', NULL, 5, 'menu', 5, true, false, false, '操作日志', NOW(), NOW())
ON CONFLICT (code) DO NOTHING;

-- ============================================================================
-- 8. 角色-菜单关联表 (bdc_role_menu)
-- ============================================================================
DO $$
DECLARE
    admin_role_id INT;
    editor_role_id INT;
    auditor_role_id INT;
    archivist_role_id INT;
    viewer_role_id INT;
BEGIN
    SELECT id INTO admin_role_id FROM bdc_role WHERE role_code = 'admin';
    SELECT id INTO editor_role_id FROM bdc_role WHERE role_code = 'data_editor';
    SELECT id INTO auditor_role_id FROM bdc_role WHERE role_code = 'data_auditor';
    SELECT id INTO archivist_role_id FROM bdc_role WHERE role_code = 'archivist';
    SELECT id INTO viewer_role_id FROM bdc_role WHERE role_code = 'viewer';

    -- admin 拥有所有菜单
    INSERT INTO bdc_role_menu (role_id, menu_id, created_at)
    SELECT admin_role_id, id, NOW() FROM bdc_menu
    ON CONFLICT DO NOTHING;

    -- data_editor 拥有OCR和模板菜单
    INSERT INTO bdc_role_menu (role_id, menu_id, created_at)
    SELECT editor_role_id, id, NOW() FROM bdc_menu
    WHERE code LIKE 'ocr%' OR code LIKE 'template%'
    ON CONFLICT DO NOTHING;

    -- data_auditor 拥有OCR结果审核菜单
    INSERT INTO bdc_role_menu (role_id, menu_id, created_at)
    SELECT auditor_role_id, id, NOW() FROM bdc_menu
    WHERE code IN ('ocr-result', 'ocr-review-workbench')
    ON CONFLICT DO NOTHING;

    -- archivist 拥有档案菜单
    INSERT INTO bdc_role_menu (role_id, menu_id, created_at)
    SELECT archivist_role_id, id, NOW() FROM bdc_menu
    WHERE code LIKE 'archive%'
    ON CONFLICT DO NOTHING;

    -- viewer 拥有只读菜单
    INSERT INTO bdc_role_menu (role_id, menu_id, created_at)
    SELECT viewer_role_id, id, NOW() FROM bdc_menu
    WHERE code IN ('ocr-task-list', 'ocr-result', 'archive-batch-list', 'template-list')
    ON CONFLICT DO NOTHING;
END $$;

-- ============================================================================
-- 9. 档案类型表 (bdc_archive_type)
-- ============================================================================
INSERT INTO bdc_archive_type (type_code, type_name, category, parent_code, match_keywords, match_logic, priority, sort_order, is_public, division_id, is_active, created_at, updated_at) VALUES
('MAINTENANCE_CONTRACT', '维修合同', '合同类', NULL, '["维修合同", "维修协议", "保养合同"]', 'any', 1, 1, true, NULL, true, NOW(), NOW()),
('SALES_CONTRACT', '买卖合同', '合同类', NULL, '["买卖合同", "销售合同", "购房合同"]', 'any', 2, 2, true, NULL, true, NOW(), NOW()),
('MORTGAGE_CONTRACT', '抵押合同', '合同类', NULL, '["抵押合同", "抵押协议"]', 'any', 3, 3, true, NULL, true, NOW(), NOW()),
('PROPERTY_CERTIFICATE', '房产证', '权证类', NULL, '["房产证", "不动产权证", "房屋所有权证"]', 'any', 4, 4, true, NULL, true, NOW(), NOW()),
('ID_CARD', '身份证', '证件类', NULL, '["身份证", "居民身份证"]', 'any', 5, 5, true, NULL, true, NOW(), NOW()),
('BUSINESS_LICENSE', '营业执照', '证件类', NULL, '["营业执照", "企业法人营业执照"]', 'any', 6, 6, true, NULL, true, NOW(), NOW()),
('SUPPLEMENT_AGREEMENT', '补充协议', '合同类', 'SALES_CONTRACT', '["补充协议", "变更协议", "补充条款"]', 'any', 1, 7, true, NULL, true, NOW(), NOW()),
('CERTIFICATE_OF_OCCUPANCY', '使用权证明', '证明类', NULL, '["使用权证明", "使用证明"]', 'any', 7, 8, true, NULL, true, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 10. 业务字段表 (bdc_business_field)
-- ============================================================================
INSERT INTO bdc_business_field (field_code, field_name, field_type, field_category, description, validation_rule, example_value, is_enum, enum_values, enum_description, is_public, division_id, is_active, sort_order, created_at, updated_at) VALUES
-- 合同类通用字段
('contract_no', '合同编号', 'text', '编号类', '合同的唯一编号', '^[A-Z0-9]{10,20}$', 'BDC20240300001', false, NULL, NULL, true, NULL, true, 1, NOW(), NOW()),
('contract_date', '合同日期', 'date', '时间类', '合同的签订日期', '^\d{4}-\d{2}-\d{2}$', '2024-03-15', false, NULL, NULL, true, NULL, true, 2, NOW(), NOW()),
('contract_amount', '合同金额', 'number', '金额类', '合同的金额', '^\d+(\.\d{2})?$', '500000.00', false, NULL, NULL, true, NULL, true, 3, NOW(), NOW()),
('property_address', '不动产地址', 'text', '地址类', '不动产的详细地址', NULL, '北京市海淀区中关村大街1号', false, NULL, NULL, true, NULL, true, 4, NOW(), NOW()),
('property_area', '不动产面积', 'number', '面积类', '不动产的建筑面积(平方米)', '^\d+(\.\d{2})?$', '120.50', false, NULL, NULL, true, NULL, true, 5, NOW(), NOW()),
('property_type', '不动产类型', 'enum', '类型类', '不动产的类型', NULL, '住宅', true, '["住宅", "商业", "办公", "工业", "其他"]', '不动产的用途类型', true, NULL, true, 6, NOW(), NOW()),

-- 当事人信息
('party_a_name', '甲方名称', 'text', '当事人信息', '合同甲方名称', NULL, '张三', false, NULL, NULL, true, NULL, true, 10, NOW(), NOW()),
('party_a_id_card', '甲方身份证号', 'text', '当事人信息', '甲方身份证号码', '^[1-9]\d{5}(18|19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]$', '110101199001011234', false, NULL, NULL, true, NULL, true, 11, NOW(), NOW()),
('party_b_name', '乙方名称', 'text', '当事人信息', '合同乙方名称', NULL, '北京某公司', false, NULL, NULL, true, NULL, true, 12, NOW(), NOW()),
('party_b_org_code', '乙方组织机构代码', 'text', '当事人信息', '乙方组织机构代码', '^[A-Z0-9]{8}-[A-Z0-9]$', '12345678-9', false, NULL, NULL, true, NULL, true, 13, NOW(), NOW()),

-- 权证类字段
('certificate_no', '证书编号', 'text', '编号类', '房产证或不动产权证的编号', NULL, 'X京(2016)海淀区不动产权第XXXX号', false, NULL, NULL, true, NULL, true, 20, NOW(), NOW()),
('owner_name', '权利人姓名', 'text', '当事人信息', '不动产权利人姓名', NULL, '李四', false, NULL, NULL, true, NULL, true, 21, NOW(), NOW()),
('owner_id_card', '权利人身份证', 'text', '当事人信息', '权利人身份证号码', '^[1-9]\d{5}(18|19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]$', '110101199001011234', false, NULL, NULL, true, NULL, true, 22, NOW(), NOW()),
('register_date', '登记日期', 'date', '时间类', '不动产登记日期', '^\d{4}-\d{2}-\d{2}$', '2024-03-15', false, NULL, NULL, true, NULL, true, 23, NOW(), NOW()),
('land_use_type', '土地用途', 'enum', '类型类', '土地使用权的用途', NULL, '城镇住宅用地', true, '["城镇住宅用地", "商服用地", "工业用地", "公共管理与公共服务用地", "其他"]', '土地用途分类', true, NULL, true, 24, NOW(), NOW()),
('building_structure', '房屋结构', 'enum', '类型类', '房屋的建筑结构', NULL, '钢筋混凝土结构', true, '["钢筋混凝土结构", "钢结构", "砖混结构", "砖木结构", "其他"]', '房屋结构分类', true, NULL, true, 25, NOW(), NOW()),
('total_floors', '总层数', 'number', '数量类', '建筑物的总层数', '^\d+$', '33', false, NULL, NULL, true, NULL, true, 26, NOW(), NOW()),
('households', '户数', 'number', '数量类', '该建筑的总户数', '^\d+$', '264', false, NULL, NULL, true, NULL, true, 27, NOW(), NOW()),

-- 证件类字段
('id_card_name', '姓名', 'text', '当事人信息', '身份证上的姓名', NULL, '王五', false, NULL, NULL, true, NULL, true, 30, NOW(), NOW()),
('id_card_gender', '性别', 'enum', '类型类', '性别', NULL, '男', true, '["男", "女"]', '性别', true, NULL, true, 31, NOW(), NOW()),
('id_card_nation', '民族', 'text', '当事人信息', '国籍/民族', NULL, '汉族', false, NULL, NULL, true, NULL, true, 32, NOW(), NOW()),
('id_card_birth', '出生日期', 'date', '时间类', '出生日期', '^\d{4}-\d{2}-\d{2}$', '1990-01-01', false, NULL, NULL, true, NULL, true, 33, NOW(), NOW()),
('id_card_address', '住址', 'text', '地址类', '身份证上的住址', NULL, '北京市朝阳区某街道某号', false, NULL, NULL, true, NULL, true, 34, NOW(), NOW()),
('id_card_issue_authority', '签发机关', 'text', '当事人信息', '身份证签发机关', NULL, '北京市公安局朝阳分局', false, NULL, NULL, true, NULL, true, 35, NOW(), NOW()),
('id_card_valid_from', '有效起始日期', 'date', '时间类', '身份证有效期的起始日期', '^\d{4}-\d{2}-\d{2}$', '2020-01-01', false, NULL, NULL, true, NULL, true, 36, NOW(), NOW()),
('id_card_valid_to', '有效截止日期', 'date', '时间类', '身份证有效期的截止日期', '^\d{4}-\d{2}-\d{2}$', '2030-01-01', false, NULL, NULL, true, NULL, true, 37, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 11. OCR模型配置表 (bdc_ocr_model)
-- ============================================================================
INSERT INTO bdc_ocr_model (model_name, provider, endpoint_url, request_headers, auth_type, auth_config, timeout_seconds, is_active, created_at, updated_at) VALUES
('glm-ocr-v1.0', 'glm-ocr', 'http://localhost:8002/api/v1/ocr', '{"Content-Type": "application/json"}', 'none', NULL, 120, true, NOW(), NOW()),
('paddleocr-vl1.5', 'paddleocr', 'http://localhost:8002/api/v1/ocr', '{"Content-Type": "application/json"}', 'none', NULL, 90, true, NOW(), NOW()),
('ceyuan-ocr-v1.0', 'ceyuan', 'http://localhost:8002/api/v1/ocr', '{"Content-Type": "application/json"}', 'none', NULL, 120, true, NOW(), NOW()),
('gpt-4o', 'custom', 'https://api.openai.com/v1', '{"Content-Type": "application/json", "Authorization": "Bearer sk-xxx"}', 'api_key', '{"model": "gpt-4o"}', 60, false, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 12. 提示词模板表 (bdc_prompt_template)
-- ============================================================================
INSERT INTO bdc_prompt_template (template_name, template_type, content, archive_type, is_public, division_id, is_active, created_at, updated_at) VALUES
('OCR合同模板-系统提示词', 'system', '你是一个专业的OCR文档识别助手。请从给定的文档图像中提取以下字段信息...', 'MAINTENANCE_CONTRACT', true, NULL, true, NOW(), NOW()),
('OCR合同模板-用户提示词', 'user', '请识别这张维修合同图片中的所有字段信息，以JSON格式返回。注意事项：每个字段是一个JSON object，必须包含name(字段在图片中的名称)、value(字段值)、bbox(字段坐标，Number[4]格式)、page(字段所在页码，Number格式)。...', 'MAINTENANCE_CONTRACT', true, NULL, true, NOW(), NOW()),
('OCR身份证模板-系统提示词', 'system', '你是一个专业的身份证OCR识别助手...', 'ID_CARD', true, NULL, true, NOW(), NOW()),
('OCR身份证模板-用户提示词', 'user', '请识别这张身份证图片...', 'ID_CARD', true, NULL, true, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 13. OCR模板表 (bdc_ocr_template)
-- ============================================================================
INSERT INTO bdc_ocr_template (id, is_deleted, deleted_at, created_at, updated_at, name, archive_type, description, model_name, system_prompt, user_prompt, output_schema, status, current_version, created_by) VALUES
('e1111111-1111-1111-1111-111111111111', false, NULL, NOW(), NOW(), '维修合同OCR模板', 'MAINTENANCE_CONTRACT', '用于识别维修合同的关键字段', 'glm-ocr-v1.0', '你是一个专业的OCR文档识别助手...', '请识别这张维修合同图片中的所有字段信息，以JSON格式返回。注意事项：每个字段是一个JSON object，必须包含name(字段在图片中的名称)、value(字段值)、bbox(字段坐标，Number[4]格式)、page(字段所在页码，Number格式)。...', '{"type": "object", "properties": {"contract_no": {"type": "string"}, "contract_date": {"type": "string"}, "property_address": {"type": "string"}},"required": ["contract_no", "contract_date"]}', 'OFFICIAL', 1, '007d2705-794a-4bfb-9794-58339ae04498'),
('e2222222-2222-2222-2222-222222222222', false, NULL, NOW(), NOW(), '身份证OCR模板', 'ID_CARD', '用于识别二代身份证', 'glm-ocr-v1.0', '你是一个专业的身份证OCR识别助手...', '请识别这张身份证图片中的所有字段...', '{"type": "object", "properties": {"name": {"type": "string"}, "id_card_no": {"type": "string"}, "address": {"type": "string"}},"required": ["name", "id_card_no"]}', 'OFFICIAL', 1, '007d2705-794a-4bfb-9794-58339ae04498'),
('e3333333-3333-3333-3333-333333333333', false, NULL, NOW(), NOW(), '房产证OCR模板', 'PROPERTY_CERTIFICATE', '用于识别不动产权证', 'glm-ocr-v1.0', '你是一个专业的权证OCR识别助手...', '请识别这张房产证图片...', '{"type": "object", "properties": {"certificate_no": {"type": "string"}, "owner_name": {"type": "string"}, "property_address": {"type": "string"}},"required": ["certificate_no"]}', 'DRAFT', 1, 'a1111111-1111-1111-1111-111111111111')
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 14. 模板版本表 (bdc_template_version)
-- ============================================================================
INSERT INTO bdc_template_version (id, created_at, updated_at, template_id, version, change_type, change_description, is_active, system_prompt, user_prompt, output_schema) VALUES
('a1111111-1111-1111-1111-111111111111', NOW(), NOW(), 'e1111111-1111-1111-1111-111111111111', '1.0.0', 'MAJOR', '初始版本', true, '你是一个专业的OCR文档识别助手...', '请识别这张维修合同图片中的所有字段信息，以JSON格式返回。注意事项：每个字段是一个JSON object，必须包含name(字段在图片中的名称)、value(字段值)、bbox(字段坐标，Number[4]格式)、page(字段所在页码，Number格式)。...', '{"type": "object", "properties": {"contract_no": {"type": "string"}, "contract_date": {"type": "string"}, "property_address": {"type": "string"}},"required": ["contract_no", "contract_date"]}'),
('a2222222-2222-2222-2222-222222222222', NOW(), NOW(), 'e2222222-2222-2222-2222-222222222222', '1.0.0', 'MAJOR', '初始版本', true, '你是一个专业的身份证OCR识别助手...', '请识别这张身份证图片...', '{"type": "object", "properties": {"name": {"type": "string"}, "id_card_no": {"type": "string"}, "address": {"type": "string"}},"required": ["name", "id_card_no"]}')
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 15. 模板字段配置表 (bdc_template_field)
-- ============================================================================
INSERT INTO bdc_template_field (id, created_at, updated_at, version_id, business_field_id, field_priority, archive_type_priority, is_required, sort_order) VALUES
('b1111111-1111-1111-1111-111111111111', NOW(), NOW(), 'a1111111-1111-1111-1111-111111111111', 1, 1, 1, true, 1),  -- contract_no
('b1111111-1111-1111-1111-111111111112', NOW(), NOW(), 'a1111111-1111-1111-1111-111111111111', 2, 2, 1, true, 2),  -- contract_date
('b1111111-1111-1111-1111-111111111113', NOW(), NOW(), 'a1111111-1111-1111-1111-111111111111', 3, 3, 2, true, 3),  -- contract_amount
('b1111111-1111-1111-1111-111111111114', NOW(), NOW(), 'a1111111-1111-1111-1111-111111111111', 4, 4, 3, false, 4),  -- property_address
('b2222222-2222-2222-2222-222222222221', NOW(), NOW(), 'a2222222-2222-2222-2222-222222222222', 15, 1, 1, true, 1),  -- name
('b2222222-2222-2222-2222-222222222222', NOW(), NOW(), 'a2222222-2222-2222-2222-222222222222', 16, 2, 1, true, 2),  -- id_card_gender
('b2222222-2222-2222-2222-222222222223', NOW(), NOW(), 'a2222222-2222-2222-2222-222222222222', 19, 3, 1, true, 3),  -- id_card_nation
('b2222222-2222-2222-2222-222222222224', NOW(), NOW(), 'a2222222-2222-2222-2222-222222222222', 20, 4, 1, true, 4),  -- id_card_birth
('b2222222-2222-2222-2222-222222222225', NOW(), NOW(), 'a2222222-2222-2222-2222-222222222222', 21, 5, 1, true, 5)   -- id_card_address
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 16. OCR返回字段配置表 (bdc_ocr_return_field)
-- ============================================================================
INSERT INTO bdc_ocr_return_field (id, created_at, updated_at, template_field_id, label, field_name, json_key, priority, description, sort_order) VALUES
('c1111111-1111-1111-1111-111111111111', NOW(), NOW(), 'b1111111-1111-1111-1111-111111111111', '合同编号', 'contract_no', 'contract_no', 1, '合同唯一编号', 1),
('c1111111-1111-1111-1111-111111111112', NOW(), NOW(), 'b1111111-1111-1111-1111-111111111112', '合同日期', 'contract_date', 'contract_date', 2, '合同签订日期', 2),
('c2222222-2222-2222-2222-222222222221', NOW(), NOW(), 'b2222222-2222-2222-2222-222222222221', '姓名', 'name', 'name', 1, '身份证姓名', 1),
('c2222222-2222-2222-2222-222222222222', NOW(), NOW(), 'b2222222-2222-2222-2222-222222222222', '性别', 'gender', 'gender', 2, '性别', 2)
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
INSERT INTO bdc_archive (id, business_id, business_type, division_id, archive_type, batch_id, archive_code, archive_title, datasource, page_count, has_file, file_status, source_data, created_at, updated_at) VALUES
(1, 'BUS2024001001', 'MAINTENANCE', 2, 'MAINTENANCE_CONTRACT', 1, 'ARCH2024001001', '2024年维修合同001号', '1100', 5, true, 'COMPLETED', '{"contract_no": "BDC20240300001", "amount": 50000}', NOW(), NOW()),
(2, 'BUS2024001002', 'MAINTENANCE', 2, 'MAINTENANCE_CONTRACT', 1, 'ARCH2024001002', '2024年维修合同002号', '1100', 3, true, 'COMPLETED', '{"contract_no": "BDC20240300002", "amount": 35000}', NOW(), NOW()),
(3, 'BUS2024001003', 'MAINTENANCE', 2, 'MAINTENANCE_CONTRACT', 1, 'ARCH2024001003', '2024年维修合同003号', '1100', 4, true, 'PROCESSING', '{"contract_no": "BDC20240300003", "amount": 42000}', NOW(), NOW()),
(4, 'BUS2024002001', 'SALES', 2, 'SALES_CONTRACT', 2, 'ARCH2024002001', '2024年买卖合同001号', '1100', 8, true, 'PENDING', '{"property": "房产1"}', NOW(), NOW()),
(5, 'ID20240001', 'ID_CARD', 3, 'ID_CARD', 3, 'ID20240001', '身份证001', '2020', 1, true, 'COMPLETED', '{"name": "张三"}', NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 19. 档案文件表 (bdc_archive_file)
-- ============================================================================
INSERT INTO bdc_archive_file (id, archive_id, file_uuid, file_name, file_path, file_size, file_type, page_number, width, height, dpi, is_preprocessed, preprocess_params, storage_location, created_at, updated_at) VALUES
(1, 1, 'file-uuid-001', '合同001_第1页.jpg', '/archive/2024/03/001_1.jpg', 1024000, 'jpg', 1, 2480, 3508, 300, true, '{"rotate": 0}', 'minio', NOW(), NOW()),
(2, 1, 'file-uuid-002', '合同001_第2页.jpg', '/archive/2024/03/001_2.jpg', 980000, 'jpg', 2, 2480, 3508, 300, true, '{"rotate": 0}', 'minio', NOW(), NOW()),
(3, 2, 'file-uuid-003', '合同002_第1页.jpg', '/archive/2024/03/002_1.jpg', 1050000, 'jpg', 1, 2480, 3508, 300, true, '{"rotate": 0}', 'minio', NOW(), NOW()),
(4, 5, 'file-uuid-004', '身份证001.jpg', '/archive/2024/03/id_001.jpg', 520000, 'jpg', 1, 2480, 3508, 300, true, '{"rotate": 0}', 'minio', NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 20. OCR任务表 (bdc_ocr_task)
-- ============================================================================
INSERT INTO bdc_ocr_task (id, task_no, division_id, task_type, task_mode, business_id, batch_id, archive_type, template_id, template_version_id, total_count, completed_count, success_count, failed_count, cancelled_count, status, progress, priority, created_by, created_at, updated_at) VALUES
(1, 'OCR202403001', 2, 'BATCH', 'MANUAL', NULL, 1, 'MAINTENANCE_CONTRACT', 'e1111111-1111-1111-1111-111111111111', 'a1111111-1111-1111-1111-111111111111', 3, 2, 2, 0, 0, 'COMPLETED', 100, 1, 1, NOW(), NOW()),
(2, 'OCR202403002', 2, 'BATCH', 'AUTO', NULL, 2, 'SALES_CONTRACT', NULL, NULL, 1, 0, 0, 0, 0, 'PENDING', 0, 0, 1, NOW(), NOW()),
(3, 'OCR202403003', 3, 'SINGLE', 'MANUAL', 'ID20240001', NULL, 'ID_CARD', 'e2222222-2222-2222-2222-222222222222', 'a2222222-2222-2222-2222-222222222222', 1, 1, 1, 0, 0, 'COMPLETED', 100, 2, 1, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 21. OCR子任务表 (bdc_ocr_subtask)
-- ============================================================================
INSERT INTO bdc_ocr_subtask (id, task_id, subtask_no, business_id, archive_id, archive_type, template_version_id, file_uuids, page_count, status, retry_count, max_retry, error_message, queue_name, queued_at, started_at, completed_at, processing_time, created_at, updated_at) VALUES
(1, 1, 'SUB20240300101', 'BUS2024001001', 1, 'MAINTENANCE_CONTRACT', 'a1111111-1111-1111-1111-111111111111', 'file-uuid-001,file-uuid-002', 2, 'COMPLETED', 0, 3, NULL, 'ocr.priority.normal', NOW(), NOW(), NOW(), 5000, NOW(), NOW()),
(2, 1, 'SUB20240300102', 'BUS2024001002', 2, 'MAINTENANCE_CONTRACT', 'a1111111-1111-1111-1111-111111111111', 'file-uuid-003', 1, 'COMPLETED', 0, 3, NULL, 'ocr.priority.normal', NOW(), NOW(), NOW(), 3500, NOW(), NOW()),
(3, 1, 'SUB20240300103', 'BUS2024001003', 3, 'MAINTENANCE_CONTRACT', 'a1111111-1111-1111-1111-111111111111', NULL, 0, 'PROCESSING', 0, 3, NULL, 'ocr.priority.normal', NOW(), NOW(), NULL, NULL, NOW(), NOW()),
(4, 3, 'SUB20240300301', 'ID20240001', 5, 'ID_CARD', 'a2222222-2222-2222-2222-222222222222', 'file-uuid-004', 1, 'COMPLETED', 0, 3, NULL, 'ocr.priority.high', NOW(), NOW(), NOW(), 2800, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 22. OCR结果表 (bdc_ocr_result)
-- ============================================================================
INSERT INTO bdc_ocr_result (id, subtask_id, business_id, business_type, division_id, archive_id, archive_type, archive_file_uuids, archive_code, template_version_id, ocr_result_json, field_name, field_value, field_source, field_priority, field_bbox, field_page, audit_user_id, audit_status, audit_passed, audit_reject_reason, audit_at, is_synced, synced_at, sync_fail_reason, version, created_at, updated_at) VALUES
(1, 1, 'BUS2024001001', 'MAINTENANCE', 2, 1, 'MAINTENANCE_CONTRACT', 'file-uuid-001,file-uuid-002', 'ARCH2024001001', 'a1111111-1111-1111-1111-111111111111', '{"raw_text": "合同编号: BDC20240300001"}', 'contract_no', 'BDC20240300001', 'contract_no', 1, '{"x": 0.1, "y": 0.2, "width": 0.3, "height": 0.05, "page": 1}', 1, NULL, 'APPROVED', true, NULL, NULL, true, NULL, NULL, 1, NOW(), NOW()),
(2, 1, 'BUS2024001001', 'MAINTENANCE', 2, 1, 'MAINTENANCE_CONTRACT', 'file-uuid-001,file-uuid-002', 'ARCH2024001001', 'a1111111-1111-1111-1111-111111111111', '{"raw_text": "签订日期: 2024-03-15"}', 'contract_date', '2024-03-15', 'contract_date', 2, '{"x": 0.1, "y": 0.3, "width": 0.2, "height": 0.05, "page": 1}', 1, NULL, 'APPROVED', true, NULL, NULL, true, NULL, NULL, 1, NOW(), NOW()),
(3, 1, 'BUS2024001001', 'MAINTENANCE', 2, 1, 'MAINTENANCE_CONTRACT', 'file-uuid-001,file-uuid-002', 'ARCH2024001001', 'a1111111-1111-1111-1111-111111111111', '{"raw_text": "金额: 50000元"}', 'contract_amount', '50000.00', 'contract_amount', 3, '{"x": 0.1, "y": 0.5, "width": 0.2, "height": 0.05, "page": 1}', 2, NULL, 'PENDING', NULL, NULL, NULL, NULL, NULL, 1, NOW(), NOW()),
(4, 4, 'ID20240001', 'ID_CARD', 3, 5, 'ID_CARD', 'file-uuid-004', 'ID20240001', 'a2222222-2222-2222-2222-222222222222', '{"raw_text": "姓名: 张三"}', 'name', '张三', 'name', 1, '{"x": 0.2, "y": 0.15, "width": 0.15, "height": 0.04, "page": 1}', 1, NULL, 'APPROVED', true, NULL, NULL, true, NULL, NULL, 1, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 23. 模板验证记录表 (bdc_template_validation)
-- ============================================================================
INSERT INTO bdc_template_validation (id, template_id, archive_id, division_id, status, ocr_result_json, mapped_result_json, satisfaction_rating, satisfaction_feedback, validated_by, validated_at, created_by, created_at, updated_at) VALUES
(1, 'e1111111-1111-1111-1111-111111111111', 1, 2, 'SUCCESS', '{"contract_no": "BDC20240300001", "contract_date": "2024-03-15"}', '{"contract_no": "BDC20240300001", "contract_date": "2024-03-15"}', 'SATISFIED', '识别效果良好，字段准确', 'a3333333-3333-3333-3333-333333333333', NOW(), 1, NOW(), NOW()),
(2, 'e2222222-2222-2222-2222-222222222222', 5, 3, 'SUCCESS', '{"name": "张三"}', '{"name": "张三"}', 'SATISFIED', '身份证识别准确', 'a3333333-3333-3333-3333-333333333333', NOW(), 1, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 24. 系统参数表 (bdc_system_param)
-- ============================================================================
INSERT INTO bdc_system_param (param_key, param_value, param_type, description, division_id, is_public, created_at, updated_at) VALUES
('ocr.max_retry_count', '3', 'NUMBER', 'OCR任务最大重试次数', NULL, true, NOW(), NOW()),
('ocr.timeout_seconds', '120', 'NUMBER', 'OCR任务超时时间（秒）', NULL, true, NOW(), NOW()),
('ocr.queue.priority.high', 'ocr.priority.high', 'STRING', '高优先级队列名称', NULL, true, NOW(), NOW()),
('ocr.queue.priority.normal', 'ocr.priority.normal', 'STRING', '普通优先级队列名称', NULL, true, NOW(), NOW()),
('ocr.queue.priority.low', 'ocr.priority.low', 'STRING', '低优先级队列名称', NULL, true, NOW(), NOW()),
('storage.minio.bucket', 'bdc-aiop-docs', 'STRING', 'MinIO存储桶名称', NULL, true, NOW(), NOW()),
('storage.oss.bucket', '', 'STRING', '阿里云OSS存储桶名称', NULL, true, NOW(), NOW()),
('archive.batch.max_size', '1000', 'NUMBER', '批次最大档案数量', NULL, true, NOW(), NOW()),
('session.token_expire_minutes', '480', 'NUMBER', '会话Token过期时间（分钟）', NULL, true, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 25. 接口配置表 (bdc_interface_config)
-- ============================================================================
INSERT INTO bdc_interface_config (interface_code, interface_name, interface_type, endpoint_url, request_method, request_headers, auth_type, auth_config, timeout_seconds, retry_count, is_active, created_at, updated_at) VALUES
('ocr-api', 'OCR识别接口', 'ocr', 'http://localhost:8000/api/v1/ocr/recognize', 'POST', '{"Content-Type": "application/json"}', 'api_key', '{"key": "dev-api-key"}', 120, 3, true, NOW(), NOW()),
('archive-api', '档案查询接口', 'archive', 'http://localhost:8000/api/v1/archive/query', 'POST', '{"Content-Type": "application/json"}', 'bearer', NULL, 30, 2, true, NOW(), NOW()),
('storage-api', '文件存储接口', 'storage', 'http://localhost:9000', 'POST', NULL, 'none', NULL, 60, 1, true, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 26. 数据源配置表 (bdc_data_source)
-- ============================================================================
INSERT INTO bdc_data_source (id, name, division_id, is_public, db_type, host, port, database_name, username, password_enc, connection_url, schema_name, is_active, last_test_at, last_test_status, created_at, updated_at) VALUES
(1, '测试Oracle数据源', 2, false, 'oracle', 'oracle.test.local', 1521, 'ORCL', 'system', 'encrypted_password', NULL, 'SYSTEM', true, NOW(), 'SUCCESS', NOW(), NOW()),
(2, '测试SQLServer数据源', 3, false, 'sql_server', 'mssql.test.local', 1433, 'TestDB', 'sa', 'encrypted_password', NULL, 'dbo', true, NOW(), 'SUCCESS', NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 27. 数据源SQL模板表 (bdc_data_source_sql)
-- ============================================================================
INSERT INTO bdc_data_source_sql (id, data_source_id, source_type, archive_type, sql_template, params_schema, result_schema, description, is_active, created_at, updated_at) VALUES
(1, 1, '1100', 'MAINTENANCE_CONTRACT', 'SELECT contract_no, contract_date, amount, address FROM v_contracts WHERE status = :status AND ROWNUM <= :limit', '{"status": "string", "limit": "number"}', '{"contract_no": "string", "contract_date": "date", "amount": "number", "address": "string"}', '维修合同查询SQL', true, NOW(), NOW()),
(2, 1, '2020', 'ID_CARD', 'SELECT name, id_card_no, gender, address FROM v_id_cards WHERE ROWNUM <= :limit', '{"limit": "number"}', '{"name": "string", "id_card_no": "string", "gender": "string", "address": "string"}', '身份证查询SQL', true, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ============================================================================
-- 28. 操作日志表 (bdc_audit_log)
-- ============================================================================
INSERT INTO bdc_audit_log (id, user_id, division_id, operation, resource_type, resource_id, request_url, request_method, request_params, response_status, error_message, ip_address, user_agent, duration_ms, created_at) VALUES
(1, 1, 2, 'LOGIN', 'session', NULL, '/api/v1/auth/login', 'POST', '{"username": "admin"}', 200, NULL, '127.0.0.1', 'Postman/7.0', 150, NOW()),
(2, 1, 2, 'CREATE', 'ocr_task', 1, '/api/v1/ocr/tasks', 'POST', '{"template_id": "t1111111-1111-1111-1111-111111111111"}', 201, NULL, '127.0.0.1', 'Postman/7.0', 320, NOW()),
(3, 1, 2, 'AUDIT', 'ocr_result', 1, '/api/v1/ocr/results/1/audit', 'POST', '{"status": "APPROVED"}', 200, NULL, '127.0.0.1', 'Postman/7.0', 80, NOW())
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
UNION ALL SELECT '系统参数表 (bdc_system_param)', COUNT(*) FROM bdc_system_param
UNION ALL SELECT '操作日志表 (bdc_audit_log)', COUNT(*) FROM bdc_audit_log;
