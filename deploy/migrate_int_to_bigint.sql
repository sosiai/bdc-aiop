-- ============================================================================
-- BDC-AIOP INTEGER -> BIGINT 迁移脚本
-- 将所有 INTEGER 类型的主键和外键改为 BIGINT
-- 执行时间: 2026-03-25
-- ============================================================================

BEGIN;

SET session_replication_role = replica;

-- ============================================================================
-- 步骤1: 删除依赖的外键约束
-- ============================================================================

-- bdc_role_menu 的外键
ALTER TABLE bdc_role_menu DROP CONSTRAINT IF EXISTS bdc_role_menu_menu_id_fkey;
ALTER TABLE bdc_role_menu DROP CONSTRAINT IF EXISTS bdc_role_menu_role_id_fkey;

-- bdc_role_permission 的外键
ALTER TABLE bdc_role_permission DROP CONSTRAINT IF EXISTS bdc_role_permission_permission_id_fkey;
ALTER TABLE bdc_role_permission DROP CONSTRAINT IF EXISTS bdc_role_permission_role_id_fkey;

-- ============================================================================
-- 步骤2: 重建表结构，将 INTEGER 改为 BIGINT
-- ============================================================================

-- 2.1 bdc_division
ALTER TABLE bdc_division ALTER COLUMN id TYPE BIGINT;

-- 2.2 bdc_role
ALTER TABLE bdc_role ALTER COLUMN id TYPE BIGINT;
ALTER TABLE bdc_role_menu ALTER COLUMN role_id TYPE BIGINT;
ALTER TABLE bdc_role_permission ALTER COLUMN role_id TYPE BIGINT;

-- 2.3 bdc_permission
ALTER TABLE bdc_permission ALTER COLUMN id TYPE BIGINT;
ALTER TABLE bdc_role_permission ALTER COLUMN permission_id TYPE BIGINT;

-- 2.4 bdc_menu
ALTER TABLE bdc_menu ALTER COLUMN id TYPE BIGINT;
ALTER TABLE bdc_role_menu ALTER COLUMN menu_id TYPE BIGINT;

-- 2.5 bdc_archive_type
ALTER TABLE bdc_archive_type ALTER COLUMN id TYPE BIGINT;

-- 2.6 bdc_business_field
ALTER TABLE bdc_business_field ALTER COLUMN id TYPE BIGINT;

-- 2.7 bdc_prompt_template
ALTER TABLE bdc_prompt_template ALTER COLUMN id TYPE BIGINT;

-- 2.8 bdc_interface_config
ALTER TABLE bdc_interface_config ALTER COLUMN id TYPE BIGINT;

-- 2.9 bdc_system_param
ALTER TABLE bdc_system_param ALTER COLUMN id TYPE BIGINT;

-- 2.10 bdc_business_source
ALTER TABLE bdc_business_source ALTER COLUMN id TYPE BIGINT;

-- 2.11 bdc_data_source
ALTER TABLE bdc_data_source ALTER COLUMN id TYPE BIGINT;

-- 2.12 bdc_data_source_sql
ALTER TABLE bdc_data_source_sql ALTER COLUMN id TYPE BIGINT;

-- 2.13 bdc_audit_log
ALTER TABLE bdc_audit_log ALTER COLUMN id TYPE BIGINT;

-- 2.14 bdc_archive_batch
ALTER TABLE bdc_archive_batch ALTER COLUMN id TYPE BIGINT;
ALTER TABLE bdc_archive_batch ALTER COLUMN division_id TYPE BIGINT;
ALTER TABLE bdc_archive_batch ALTER COLUMN data_source_id TYPE BIGINT;
ALTER TABLE bdc_archive_batch ALTER COLUMN data_source_sql_id TYPE BIGINT;
ALTER TABLE bdc_archive_batch ALTER COLUMN created_by TYPE BIGINT;

-- 2.15 bdc_archive
ALTER TABLE bdc_archive ALTER COLUMN id TYPE BIGINT;
ALTER TABLE bdc_archive ALTER COLUMN division_id TYPE BIGINT;
ALTER TABLE bdc_archive ALTER COLUMN batch_id TYPE BIGINT;

-- 2.16 bdc_archive_file
ALTER TABLE bdc_archive_file ALTER COLUMN id TYPE BIGINT;
ALTER TABLE bdc_archive_file ALTER COLUMN archive_id TYPE BIGINT;

-- ============================================================================
-- 步骤3: 重建外键约束
-- ============================================================================

-- bdc_role_menu 外键
ALTER TABLE bdc_role_menu ADD CONSTRAINT bdc_role_menu_role_id_fkey FOREIGN KEY (role_id) REFERENCES bdc_role(id);
ALTER TABLE bdc_role_menu ADD CONSTRAINT bdc_role_menu_menu_id_fkey FOREIGN KEY (menu_id) REFERENCES bdc_menu(id);

-- bdc_role_permission 外键
ALTER TABLE bdc_role_permission ADD CONSTRAINT bdc_role_permission_role_id_fkey FOREIGN KEY (role_id) REFERENCES bdc_role(id);
ALTER TABLE bdc_role_permission ADD CONSTRAINT bdc_role_permission_permission_id_fkey FOREIGN KEY (permission_id) REFERENCES bdc_permission(id);

SET session_replication_role = DEFAULT;

COMMIT;

-- ============================================================================
-- 验证结果
-- ============================================================================
SELECT 'Migration completed' AS status;

-- 检查所有 id 列的类型
SELECT table_name, column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'public'
AND column_name = 'id'
AND table_name NOT LIKE '%_his'
ORDER BY table_name;
