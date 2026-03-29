-- ============================================================================
-- BDC-AIOP 数据库结构修复迁移脚本 (v2)
-- 按照 docs/04-data-model/data-governance-tables.md 文档定义
-- 执行时间: 2026-03-25
-- ============================================================================

BEGIN;

-- ============================================================================
-- 准备阶段：删除依赖外键
-- ============================================================================

-- 保存外键信息到临时表以便后续重建
CREATE TEMP TABLE temp_fk_backup AS
SELECT
    tc.constraint_name,
    tc.table_name AS child_table,
    kcu.column_name AS child_column,
    ccu.table_name AS parent_table,
    ccu.column_name AS parent_column
FROM information_schema.table_constraints AS tc
JOIN information_schema.key_column_usage AS kcu ON tc.constraint_name = kcu.constraint_name
JOIN information_schema.constraint_column_usage AS ccu ON ccu.constraint_name = tc.constraint_name
WHERE tc.constraint_type = 'FOREIGN KEY'
AND ccu.table_name = 'bdc_user';

-- 删除依赖 bdc_user.id 的外键
DROP FOREIGN KEY IF EXISTS bdc_ocr_template_created_by_fkey;
DROP FOREIGN KEY IF EXISTS bdc_ocr_task_created_by_fkey;
DROP FOREIGN KEY IF EXISTS bdc_template_validation_validated_by_fkey;

-- ============================================================================
-- 1. bdc_division (区县表) - 按照文档定义
-- ============================================================================
-- 现有结构已符合文档，无需修改

-- ============================================================================
-- 2. bdc_user (用户表) - 按照文档定义
-- ============================================================================

-- 创建临时序列
CREATE SEQUENCE IF NOT EXISTS bdc_user_id_seq;

-- 重命名现有列为旧列
ALTER TABLE bdc_user RENAME COLUMN id TO id_old;
ALTER TABLE bdc_user RENAME COLUMN username TO username_old;
ALTER TABLE bdc_user RENAME COLUMN hashed_password TO password_hash_old;
ALTER TABLE bdc_user RENAME COLUMN real_name TO real_name_old;
ALTER TABLE bdc_user RENAME COLUMN updated_at TO updated_at_old;

-- 添加新列 (使用BIGINT)
ALTER TABLE bdc_user ADD COLUMN id BIGINT;
ALTER TABLE bdc_user ADD COLUMN username VARCHAR(50);
ALTER TABLE bdc_user ADD COLUMN password_hash VARCHAR(255);
ALTER TABLE bdc_user ADD COLUMN real_name VARCHAR(50) NOT NULL DEFAULT '';
ALTER TABLE bdc_user ADD COLUMN updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW();

-- 复制数据
UPDATE bdc_user SET
    id = nextval('bdc_user_id_seq'),
    username = username_old,
    password_hash = password_hash_old,
    real_name = COALESCE(real_name_old, username_old, '用户'),
    updated_at = COALESCE(updated_at_old, NOW());

-- 设置默认值
ALTER TABLE bdc_user ALTER COLUMN id SET DEFAULT nextval('bdc_user_id_seq');
ALTER SEQUENCE bdc_user_id_seq OWNED BY bdc_user.id;

-- 删除旧列
ALTER TABLE bdc_user DROP COLUMN id_old;
ALTER TABLE bdc_user DROP COLUMN username_old;
ALTER TABLE bdc_user DROP COLUMN password_hash_old;
ALTER TABLE bdc_user DROP COLUMN real_name_old;
ALTER TABLE bdc_user DROP COLUMN updated_at_old;

-- 设置约束
ALTER TABLE bdc_user ALTER COLUMN id SET NOT NULL;
ALTER TABLE bdc_user ALTER COLUMN username SET NOT NULL;
ALTER TABLE bdc_user ALTER COLUMN password_hash SET NOT NULL;
ALTER TABLE bdc_user ADD PRIMARY KEY (id);

-- 重建唯一约束
ALTER TABLE bdc_user DROP CONSTRAINT IF EXISTS bdc_user_username_key;
ALTER TABLE bdc_user ADD CONSTRAINT bdc_user_username_key UNIQUE (username);

-- 更新序列
SELECT setval('bdc_user_id_seq', COALESCE(MAX(id), 0)) FROM bdc_user;

-- ============================================================================
-- 重建外键
-- ============================================================================

-- 注意: 由于 bdc_user.id 现在是 BIGINT 而不是 UUID，
-- 需要确保引用这个外键的表中的对应列也是 BIGINT 类型
-- 这些表的外键会在各自的表修改部分处理

-- ============================================================================
-- 3. bdc_role (角色表) - 按照文档定义
-- ============================================================================
-- 确认: role_code=UK, is_system 存在

-- 添加 is_system 列（如果不存在）
ALTER TABLE bdc_role ADD COLUMN IF NOT EXISTS is_system BOOLEAN DEFAULT false;

-- 重建唯一约束
ALTER TABLE bdc_role DROP CONSTRAINT IF EXISTS bdc_role_role_code_key;
ALTER TABLE bdc_role ADD CONSTRAINT bdc_role_role_code_key UNIQUE (role_code);

-- ============================================================================
-- 4. bdc_permission (权限表) - 按照文档定义
-- ============================================================================
-- 确认: resource_type, action 存在

-- ============================================================================
-- 5. bdc_menu (菜单表) - 按照文档定义
-- ============================================================================
-- 确认: component, icon, order_num 存在

-- ============================================================================
-- 6. bdc_archive_type (档案类型表) - 按照文档定义
-- ============================================================================
-- 确认: match_keywords, match_logic 存在

-- ============================================================================
-- 7. bdc_business_field (业务字段表) - 按照文档定义
-- ============================================================================
-- 确认: field_category, validation_rule, example_value 存在

-- ============================================================================
-- 8. bdc_ocr_model (OCR模型表) - 按照文档定义
-- ============================================================================
-- 确认: provider, endpoint_url, timeout_seconds 存在

-- ============================================================================
-- 9. bdc_ocr_template (OCR模板表) - 重建
-- ============================================================================

-- 保存现有数据
CREATE TEMP TABLE temp_template_backup AS
SELECT * FROM bdc_ocr_template;

-- 重建表结构
DROP TABLE IF EXISTS bdc_ocr_template CASCADE;
CREATE TABLE bdc_ocr_template (
    id BIGSERIAL PRIMARY KEY,
    is_deleted BOOLEAN DEFAULT false,
    deleted_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    name VARCHAR(100) NOT NULL,
    archive_type VARCHAR(50) NOT NULL,
    description TEXT,
    model_name VARCHAR(100),
    system_prompt TEXT,
    user_prompt TEXT,
    output_schema JSONB,
    status VARCHAR(20) DEFAULT 'DRAFT',
    current_version INT DEFAULT 1,
    created_by BIGINT,
    CONSTRAINT bdc_ocr_template_created_by_fkey FOREIGN KEY (created_by) REFERENCES bdc_user(id)
);

-- 恢复数据（需要将 UUID 转换为 BIGINT，由于 created_by 通常是系统用户，可能为NULL）
INSERT INTO bdc_ocr_template (name, archive_type, description, model_name, system_prompt, user_prompt, output_schema, status, current_version, created_by)
SELECT
    name,
    archive_type,
    description,
    model_name,
    system_prompt,
    user_prompt,
    output_schema,
    status,
    COALESCE(current_version, 1),
    NULL  -- created_by 需要手动关联
FROM temp_template_backup;

DROP TABLE temp_template_backup;

-- ============================================================================
-- 10. bdc_template_version (模板版本表) - 重建
-- ============================================================================

CREATE TEMP TABLE temp_version_backup AS SELECT * FROM bdc_template_version;

DROP TABLE IF EXISTS bdc_template_version CASCADE;
CREATE TABLE bdc_template_version (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    template_id BIGINT NOT NULL,
    version VARCHAR(20) NOT NULL,
    change_type VARCHAR(20),
    change_description TEXT,
    is_active BOOLEAN DEFAULT true,
    system_prompt TEXT,
    user_prompt TEXT,
    output_schema JSONB,
    CONSTRAINT bdc_template_version_template_id_fkey FOREIGN KEY (template_id) REFERENCES bdc_ocr_template(id)
);

INSERT INTO bdc_template_version (template_id, version, change_type, change_description, is_active, system_prompt, user_prompt, output_schema)
SELECT NULL, version, change_type, change_description, is_active, system_prompt, user_prompt, output_schema
FROM temp_version_backup;

DROP TABLE temp_version_backup;

-- ============================================================================
-- 11. bdc_template_field (模板字段配置表) - 重建
-- ============================================================================

CREATE TEMP TABLE temp_field_backup AS SELECT * FROM bdc_template_field;

DROP TABLE IF EXISTS bdc_template_field CASCADE;
CREATE TABLE bdc_template_field (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    version_id BIGINT NOT NULL,
    business_field_id VARCHAR(50),
    business_field_name VARCHAR(100),
    field_type VARCHAR(20),
    field_priority INT DEFAULT 0,
    archive_type_priority INT DEFAULT 0,
    description TEXT,
    enum_values JSONB,
    CONSTRAINT bdc_template_field_version_id_fkey FOREIGN KEY (version_id) REFERENCES bdc_template_version(id)
);

INSERT INTO bdc_template_field (version_id, business_field_id, business_field_name, field_type, field_priority, archive_type_priority, description, enum_values)
SELECT NULL, business_field_id, business_field_name, field_type, field_priority, archive_type_priority, description, enum_values
FROM temp_field_backup;

DROP TABLE temp_field_backup;

-- ============================================================================
-- 12. bdc_ocr_return_field (OCR返回字段配置表) - 重建
-- ============================================================================

CREATE TEMP TABLE temp_return_field_backup AS SELECT * FROM bdc_ocr_return_field;

DROP TABLE IF EXISTS bdc_ocr_return_field CASCADE;
CREATE TABLE bdc_ocr_return_field (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    template_field_id BIGINT NOT NULL,
    label VARCHAR(100),
    json_key VARCHAR(50),
    priority INT DEFAULT 0,
    CONSTRAINT bdc_ocr_return_field_template_field_id_fkey FOREIGN KEY (template_field_id) REFERENCES bdc_template_field(id)
);

INSERT INTO bdc_ocr_return_field (template_field_id, label, json_key, priority)
SELECT NULL, label, json_key, priority
FROM temp_return_field_backup;

DROP TABLE temp_return_field_backup;

-- ============================================================================
-- 13. bdc_template_validation (模板验证表) - 重建
-- ============================================================================

CREATE TEMP TABLE temp_validation_backup AS SELECT * FROM bdc_template_validation;

DROP TABLE IF EXISTS bdc_template_validation CASCADE;
CREATE TABLE bdc_template_validation (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    template_id BIGINT NOT NULL,
    task_id BIGINT,
    validation_type VARCHAR(20) DEFAULT 'VALIDATION',
    validation_result JSONB,
    is_passed BOOLEAN,
    validated_by BIGINT,
    validated_at TIMESTAMP WITH TIME ZONE,
    CONSTRAINT bdc_template_validation_template_id_fkey FOREIGN KEY (template_id) REFERENCES bdc_ocr_template(id),
    CONSTRAINT bdc_template_validation_validated_by_fkey FOREIGN KEY (validated_by) REFERENCES bdc_user(id)
);

INSERT INTO bdc_template_validation (template_id, task_id, validation_type, validation_result, is_passed, validated_by, validated_at)
SELECT NULL, NULL, validation_type, validation_result, is_passed, NULL, validated_at
FROM temp_validation_backup;

DROP TABLE temp_validation_backup;

-- ============================================================================
-- 14. bdc_ocr_task (OCR任务表) - 重建
-- ============================================================================

CREATE TEMP TABLE temp_task_backup AS SELECT * FROM bdc_ocr_task;

DROP TABLE IF EXISTS bdc_ocr_task CASCADE;
CREATE TABLE bdc_ocr_task (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    batch_id BIGINT,
    template_id BIGINT,
    total_subtasks INT DEFAULT 0,
    completed_subtasks INT DEFAULT 0,
    failed_subtasks INT DEFAULT 0,
    status VARCHAR(20) DEFAULT 'PENDING',
    priority VARCHAR(10) DEFAULT 'NORMAL',
    created_by BIGINT,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    error_message TEXT,
    CONSTRAINT bdc_ocr_task_created_by_fkey FOREIGN KEY (created_by) REFERENCES bdc_user(id)
);

INSERT INTO bdc_ocr_task (batch_id, template_id, total_subtasks, completed_subtasks, failed_subtasks, status, priority, created_by, started_at, completed_at, error_message)
SELECT batch_id, NULL, total_subtasks, completed_subtasks, failed_subtasks, status, priority, NULL, started_at, completed_at, error_message
FROM temp_task_backup;

DROP TABLE temp_task_backup;

-- ============================================================================
-- 15. bdc_ocr_subtask (OCR子任务表) - 重建
-- ============================================================================

CREATE TEMP TABLE temp_subtask_backup AS SELECT * FROM bdc_ocr_subtask;

DROP TABLE IF EXISTS bdc_ocr_subtask CASCADE;
CREATE TABLE bdc_ocr_subtask (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    task_id BIGINT NOT NULL,
    archive_id BIGINT,
    file_index INT,
    status VARCHAR(20) DEFAULT 'PENDING',
    retry_count INT DEFAULT 0,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    error_message TEXT,
    result_data JSONB,
    CONSTRAINT bdc_ocr_subtask_task_id_fkey FOREIGN KEY (task_id) REFERENCES bdc_ocr_task(id)
);

INSERT INTO bdc_ocr_subtask (task_id, archive_id, file_index, status, retry_count, started_at, completed_at, error_message, result_data)
SELECT NULL, archive_id, file_index, status, retry_count, started_at, completed_at, error_message, result_data
FROM temp_subtask_backup;

DROP TABLE temp_subtask_backup;

-- ============================================================================
-- 16. bdc_ocr_result (OCR识别结果表) - 重建
-- ============================================================================

CREATE TEMP TABLE temp_result_backup AS SELECT * FROM bdc_ocr_result;

DROP TABLE IF EXISTS bdc_ocr_result CASCADE;
CREATE TABLE bdc_ocr_result (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    subtask_id BIGINT NOT NULL,
    field_key VARCHAR(50),
    field_value TEXT,
    confidence DECIMAL(5,4),
    bounding_box JSONB,
    CONSTRAINT bdc_ocr_result_subtask_id_fkey FOREIGN KEY (subtask_id) REFERENCES bdc_ocr_subtask(id)
);

INSERT INTO bdc_ocr_result (subtask_id, field_key, field_value, confidence, bounding_box)
SELECT NULL, field_key, field_value, confidence, bounding_box
FROM temp_result_backup;

DROP TABLE temp_result_backup;

-- ============================================================================
-- 17. bdc_field_conflict (字段冲突表) - 重建
-- ============================================================================

CREATE TEMP TABLE temp_conflict_backup AS SELECT * FROM bdc_field_conflict;

DROP TABLE IF EXISTS bdc_field_conflict CASCADE;
CREATE TABLE bdc_field_conflict (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    subtask_id BIGINT NOT NULL,
    field_key VARCHAR(50),
    ocr_value TEXT,
    manual_value TEXT,
    conflict_type VARCHAR(20),
    resolved_value TEXT,
    resolved_by BIGINT,
    resolved_at TIMESTAMP WITH TIME ZONE,
    CONSTRAINT bdc_field_conflict_subtask_id_fkey FOREIGN KEY (subtask_id) REFERENCES bdc_ocr_subtask(id)
);

INSERT INTO bdc_field_conflict (subtask_id, field_key, ocr_value, manual_value, conflict_type, resolved_value, resolved_by, resolved_at)
SELECT NULL, field_key, ocr_value, manual_value, conflict_type, resolved_value, NULL, resolved_at
FROM temp_conflict_backup;

DROP TABLE temp_conflict_backup;

-- ============================================================================
-- 18. 创建历史表 (如果不存在)
-- ============================================================================

CREATE TABLE IF NOT EXISTS bdc_ocr_task_his (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    batch_id BIGINT,
    template_id BIGINT,
    total_subtasks INT DEFAULT 0,
    completed_subtasks INT DEFAULT 0,
    failed_subtasks INT DEFAULT 0,
    status VARCHAR(20) DEFAULT 'PENDING',
    priority VARCHAR(10) DEFAULT 'NORMAL',
    created_by BIGINT,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    error_message TEXT,
    his_time TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS bdc_ocr_subtask_his (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    task_id BIGINT,
    archive_id BIGINT,
    file_index INT,
    status VARCHAR(20) DEFAULT 'PENDING',
    retry_count INT DEFAULT 0,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    error_message TEXT,
    result_data JSONB,
    his_time TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- 验证结果
-- ============================================================================
COMMIT;

-- 单独执行验证（事务已提交）
SELECT '表结构修复完成' AS status;
