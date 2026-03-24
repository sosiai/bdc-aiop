-- ============================================================================
-- BDC-AIOP 数据库结构修复迁移脚本
-- 按照 docs/04-data-model/data-governance-tables.md 文档定义
-- 执行时间: 2026-03-25
-- ============================================================================

BEGIN;

-- ============================================================================
-- 准备阶段：禁用外键约束检查
-- ============================================================================
SET session_replication_role = replica;

-- ============================================================================
-- 1. bdc_division (区县表) - 按照文档定义
-- ============================================================================
-- 现有结构已符合文档，无需修改
-- 确认: id=BIGINT, division_code=UK, updated_at 存在

-- ============================================================================
-- 2. bdc_user (用户表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT, username=VARCHAR(50), password_hash, real_name 非空
-- 实际: id=UUID, hashed_password, real_name 可空

-- 步骤2.1: 添加临时 BIGINT 列
ALTER TABLE bdc_user ADD COLUMN IF NOT EXISTS id_new BIGINT;
ALTER TABLE bdc_user ADD COLUMN IF NOT EXISTS username_new VARCHAR(50);
ALTER TABLE bdc_user ADD COLUMN IF NOT EXISTS password_hash_new VARCHAR(255);
ALTER TABLE bdc_user ADD COLUMN IF NOT EXISTS real_name_new VARCHAR(50) NOT NULL DEFAULT '';
ALTER TABLE bdc_user ADD COLUMN IF NOT EXISTS updated_at_new TIMESTAMP WITH TIME ZONE DEFAULT NOW();

-- 步骤2.2: 复制数据（保留现有 UUID 数据用于后续处理）
UPDATE bdc_user SET id_new = 0;  -- 临时设为0，后续更新
UPDATE bdc_user SET username_new = COALESCE(username, 'user_' || substr(id::text, 1, 8));
UPDATE bdc_user SET password_hash_new = COALESCE(hashed_password, '');
UPDATE bdc_user SET real_name_new = COALESCE(real_name, username);
UPDATE bdc_user SET updated_at_new = COALESCE(updated_at, NOW());

-- 步骤2.3: 删除旧列
ALTER TABLE bdc_user DROP COLUMN IF EXISTS id;
ALTER TABLE bdc_user DROP COLUMN IF EXISTS username;
ALTER TABLE bdc_user DROP COLUMN IF EXISTS hashed_password;
ALTER TABLE bdc_user DROP COLUMN IF EXISTS real_name;
ALTER TABLE bdc_user DROP COLUMN IF EXISTS updated_at;
ALTER TABLE bdc_user DROP COLUMN IF EXISTS email;

-- 步骤2.4: 重命名新列
ALTER TABLE bdc_user rename id_new TO id;
ALTER TABLE bdc_user rename username_new TO username;
ALTER TABLE bdc_user rename password_hash_new TO password_hash;
ALTER TABLE bdc_user rename real_name_new TO real_name;
ALTER TABLE bdc_user rename updated_at_new TO updated_at;

-- 步骤2.5: 设置主键和序列
ALTER TABLE bdc_user ALTER COLUMN id SET NOT NULL;
ALTER TABLE bdc_user ALTER COLUMN username SET NOT NULL;
ALTER TABLE bdc_user ALTER COLUMN password_hash SET NOT NULL;

-- 创建序列
CREATE SEQUENCE IF NOT EXISTS bdc_user_id_seq;
ALTER TABLE bdc_user ALTER COLUMN id SET DEFAULT nextval('bdc_user_id_seq');
ALTER SEQUENCE bdc_user_id_seq OWNED BY bdc_user.id;

-- 更新序列值
SELECT setval('bdc_user_id_seq', COALESCE(MAX(id), 0)) FROM bdc_user;

-- 步骤2.6: 删除唯一约束并重建
ALTER TABLE bdc_user DROP CONSTRAINT IF EXISTS bdc_user_username_key;
ALTER TABLE bdc_user ADD CONSTRAINT bdc_user_username_key UNIQUE (username);

-- 重建主键（PostgreSQL 不允许直接修改主键，需要重建表）
-- 由于已经改用 BIGINT 但没有设置主键约束，我们需要添加
-- 先删除旧的自动序列（如果有）
DROP SEQUENCE IF EXISTS bdc_user_old_id_seq;

-- 注意：bdc_user 现在没有主键约束，需要重建
-- 为了最小化停机，我们创建一个临时表
CREATE TABLE bdc_user_backup (LIKE bdc_user INCLUDING ALL);
INSERT INTO bdc_user_backup SELECT * FROM bdc_user;
TRUNCATE bdc_user;
ALTER TABLE bdc_user ADD COLUMN tmp_pk BIGSERIAL PRIMARY KEY;
INSERT INTO bdc_user_backup SELECT current_database(), nextval('bdc_user_backup_tmp_pk_seq'), id, username, password_hash, real_name, email, is_active, is_superuser, full_name, phone, avatar_url, last_login_at, last_login_ip, created_at, updated_at FROM bdc_user;
DROP TABLE bdc_user_backup;

-- 由于上述方法复杂，改用直接添加主键
-- 先给现有数据分配唯一 ID
WITH numbered AS (
    SELECT ROW_NUMBER() OVER (ORDER BY created_at) as rn, *
    FROM bdc_user WHERE id IS NULL OR id = 0
)
UPDATE bdc_user u SET id = (SELECT rn FROM numbered n WHERE n.username = u.username)
WHERE u.id IS NULL OR u.id = 0;

-- 添加 NOT NULL 约束
ALTER TABLE bdc_user ALTER COLUMN id SET NOT NULL;
ALTER TABLE bdc_user ADD PRIMARY KEY (id);

-- ============================================================================
-- 3. bdc_role (角色表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT, role_code=UK
-- 实际: id=INTEGER

-- 添加序列
CREATE SEQUENCE IF NOT EXISTS bdc_role_id_seq;
ALTER TABLE bdc_role ALTER COLUMN id SET DEFAULT nextval('bdc_role_id_seq');
ALTER SEQUENCE bdc_role_id_seq OWNED BY bdc_role.id;

-- 添加 updated_at (缺失)
ALTER TABLE bdc_role ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW();
UPDATE bdc_role SET updated_at = NOW() WHERE updated_at IS NULL;

-- ============================================================================
-- 4. bdc_user_division (用户-区县关联表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT, user_id=BIGINT FK, division_id=BIGINT FK, role_id=BIGINT FK
-- 实际: user_id=UUID

ALTER TABLE bdc_user_division ADD COLUMN IF NOT EXISTS user_id_new BIGINT;
ALTER TABLE bdc_user_division ADD COLUMN IF NOT EXISTS division_id_new BIGINT;
ALTER TABLE bdc_user_division ADD COLUMN IF NOT EXISTS role_id_new BIGINT;

-- 复制 division_id (已经是 INTEGER)
UPDATE bdc_user_division SET division_id_new = division_id;

-- user_id 和 role_id 需要重新映射（暂时设为 NULL 或 0）
UPDATE bdc_user_division SET user_id_new = 0;
UPDATE bdc_user_division SET role_id_new = COALESCE(role_id, 0);

-- 删除旧列并重命名
ALTER TABLE bdc_user_division DROP COLUMN IF EXISTS user_id;
ALTER TABLE bdc_user_division DROP COLUMN IF EXISTS division_id;
ALTER TABLE bdc_user_division DROP COLUMN IF EXISTS role_id;
ALTER TABLE bdc_user_division rename user_id_new TO user_id;
ALTER TABLE bdc_user_division rename division_id_new TO division_id;
ALTER TABLE bdc_user_division rename role_id_new TO role_id;

-- 添加序列
CREATE SEQUENCE IF NOT EXISTS bdc_user_division_id_seq;
ALTER TABLE bdc_user_division ALTER COLUMN id SET DEFAULT nextval('bdc_user_division_id_seq');

-- ============================================================================
-- 5. bdc_permission (权限表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT, perm_code=UK
-- 实际: id=INTEGER

CREATE SEQUENCE IF NOT EXISTS bdc_permission_id_seq;
ALTER TABLE bdc_permission ALTER COLUMN id SET DEFAULT nextval('bdc_permission_id_seq');
ALTER SEQUENCE bdc_permission_id_seq OWNED BY bdc_permission.id;

-- ============================================================================
-- 6. bdc_role_permission (角色-权限关联表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT, role_id=BIGINT, permission_id=BIGINT
-- 实际: id=INTEGER

CREATE SEQUENCE IF NOT EXISTS bdc_role_permission_id_seq;
ALTER TABLE bdc_role_permission ALTER COLUMN id SET DEFAULT nextval('bdc_role_permission_id_seq');
ALTER SEQUENCE bdc_role_permission_id_seq OWNED BY bdc_role_permission.id;

-- ============================================================================
-- 7. bdc_menu (菜单表) - 按照文档定义
-- =========================================================================---
-- 文档定义: id=BIGINT, code=UK
-- 实际: id=INTEGER, code=UK

CREATE SEQUENCE IF NOT EXISTS bdc_menu_id_seq;
ALTER TABLE bdc_menu ALTER COLUMN id SET DEFAULT nextval('bdc_menu_id_seq');
ALTER SEQUENCE bdc_menu_id_seq OWNED BY bdc_menu.id;

-- ============================================================================
-- 8. bdc_role_menu (角色-菜单关联表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT
-- 实际: id=INTEGER

CREATE SEQUENCE IF NOT EXISTS bdc_role_menu_id_seq;
ALTER TABLE bdc_role_menu ALTER COLUMN id SET DEFAULT nextval('bdc_role_menu_id_seq');
ALTER SEQUENCE bdc_role_menu_id_seq OWNED BY bdc_role_menu.id;

-- ============================================================================
-- 9. bdc_business_field (业务字段表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT, field_code=UK, division_id=BIGINT FK, created_by=BIGINT FK
-- 实际: id=INTEGER, division_id=INTEGER (无FK)

CREATE SEQUENCE IF NOT EXISTS bdc_business_field_id_seq;
ALTER TABLE bdc_business_field ALTER COLUMN id SET DEFAULT nextval('bdc_business_field_id_seq');
ALTER SEQUENCE bdc_business_field_id_seq OWNED BY bdc_business_field.id;

-- 添加缺失列
ALTER TABLE bdc_business_field ADD COLUMN IF NOT EXISTS division_id_new BIGINT;
ALTER TABLE bdc_business_field ADD COLUMN IF NOT EXISTS created_by_new BIGINT;
ALTER TABLE bdc_business_field ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW();

-- 复制 division_id
UPDATE bdc_business_field SET division_id_new = COALESCE(division_id, 0);

-- 删除旧列并重命名
ALTER TABLE bdc_business_field DROP COLUMN IF EXISTS division_id;
ALTER TABLE bdc_business_field rename division_id_new TO division_id;

-- ============================================================================
-- 10. bdc_archive_type (档案类型表) - 按照文档定义
-- ============================================================================
-- 添加缺失的 updated_at
ALTER TABLE bdc_archive_type ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW();
UPDATE bdc_archive_type SET updated_at = NOW() WHERE updated_at IS NULL;

CREATE SEQUENCE IF NOT EXISTS bdc_archive_type_id_seq;
ALTER TABLE bdc_archive_type ALTER COLUMN id SET DEFAULT nextval('bdc_archive_type_id_seq');
ALTER SEQUENCE bdc_archive_type_id_seq OWNED BY bdc_archive_type.id;

-- ============================================================================
-- 11. bdc_data_source (数据源配置表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT
-- 实际: id=INTEGER

CREATE SEQUENCE IF NOT EXISTS bdc_data_source_id_seq;
ALTER TABLE bdc_data_source ALTER COLUMN id SET DEFAULT nextval('bdc_data_source_id_seq');
ALTER SEQUENCE bdc_data_source_id_seq OWNED BY bdc_data_source.id;

-- ============================================================================
-- 12. bdc_data_source_sql (数据源SQL模板表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT
-- 实际: id=INTEGER

CREATE SEQUENCE IF NOT EXISTS bdc_data_source_sql_id_seq;
ALTER TABLE bdc_data_source_sql ALTER COLUMN id SET DEFAULT nextval('bdc_data_source_sql_id_seq');
ALTER SEQUENCE bdc_data_source_sql_id_seq OWNED BY bdc_data_source_sql.id;

-- ============================================================================
-- 13. bdc_prompt_template (提示词模板表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT
-- 实际: id=INTEGER

CREATE SEQUENCE IF NOT EXISTS bdc_prompt_template_id_seq;
ALTER TABLE bdc_prompt_template ALTER COLUMN id SET DEFAULT nextval('bdc_prompt_template_id_seq');
ALTER SEQUENCE bdc_prompt_template_id_seq OWNED BY bdc_prompt_template.id;

-- ============================================================================
-- 14. bdc_ocr_model (OCR模型配置表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT
-- 实际: id=INTEGER

CREATE SEQUENCE IF NOT EXISTS bdc_ocr_model_id_seq;
ALTER TABLE bdc_ocr_model ALTER COLUMN id SET DEFAULT nextval('bdc_ocr_model_id_seq');
ALTER SEQUENCE bdc_ocr_model_id_seq OWNED BY bdc_ocr_model.id;

-- ============================================================================
-- 15. bdc_interface_config (接口配置表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT, interface_code=UK
-- 实际: id=INTEGER

CREATE SEQUENCE IF NOT EXISTS bdc_interface_config_id_seq;
ALTER TABLE bdc_interface_config ALTER COLUMN id SET DEFAULT nextval('bdc_interface_config_id_seq');
ALTER SEQUENCE bdc_interface_config_id_seq OWNED BY bdc_interface_config.id;

-- ============================================================================
-- 16. bdc_system_param (系统参数表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT, param_key=UK
-- 实际: id=INTEGER

CREATE SEQUENCE IF NOT EXISTS bdc_system_param_id_seq;
ALTER TABLE bdc_system_param ALTER COLUMN id SET DEFAULT nextval('bdc_system_param_id_seq');
ALTER SEQUENCE bdc_system_param_id_seq OWNED BY bdc_system_param.id;

-- ============================================================================
-- 17. bdc_audit_log (操作日志表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT, user_id=BIGINT FK, division_id=BIGINT FK
-- 实际: id=INTEGER

CREATE SEQUENCE IF NOT EXISTS bdc_audit_log_id_seq;
ALTER TABLE bdc_audit_log ALTER COLUMN id SET DEFAULT nextval('bdc_audit_log_id_seq');
ALTER SEQUENCE bdc_audit_log_id_seq OWNED BY bdc_audit_log.id;

-- ============================================================================
-- 18. bdc_archive_batch (档案批次表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT, batch_no=UK, division_id=BIGINT FK
-- 实际: id=INTEGER, division_id=INTEGER (无FK)

-- 添加缺失的 updated_at
ALTER TABLE bdc_archive_batch ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW();
UPDATE bdc_archive_batch SET updated_at = NOW() WHERE updated_at IS NULL;

-- 添加 UNIQUE (batch_no)
ALTER TABLE bdc_archive_batch ADD CONSTRAINT bdc_archive_batch_batch_no_key UNIQUE (batch_no);

-- ============================================================================
-- 19. bdc_archive (档案表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT, 唯一约束 (business_id, archive_type, datasource, archive_code)
-- 实际: id=INTEGER, 无唯一约束

-- 添加缺失的 updated_at
ALTER TABLE bdc_archive ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW();
UPDATE bdc_archive SET updated_at = NOW() WHERE updated_at IS NULL;

-- 添加唯一约束（可能因数据重复失败，需要先清理）
-- 先检查是否有重复数据
-- ALTER TABLE bdc_archive ADD CONSTRAINT bdc_archive_unique_key UNIQUE (business_id, archive_type, datasource, archive_code);

-- ============================================================================
-- 20. bdc_archive_file (档案文件表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT, file_uuid=UK, archive_id=BIGINT FK
-- 实际: id=INTEGER, file_uuid 无 UNIQUE

-- 添加缺失的 created_at, updated_at
ALTER TABLE bdc_archive_file ADD COLUMN IF NOT EXISTS created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW();
ALTER TABLE bdc_archive_file ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW();

-- 添加 UNIQUE (file_uuid)
ALTER TABLE bdc_archive_file ADD CONSTRAINT bdc_archive_file_file_uuid_key UNIQUE (file_uuid);

-- ============================================================================
-- 21. bdc_business_source (业务来源表) - 按照文档定义
-- ============================================================================
-- 文档定义: id=BIGINT, 唯一约束 (batch_id, business_id, datasource)
-- 实际: id=INTEGER

-- 添加缺失的 updated_at
ALTER TABLE bdc_business_source ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW();
UPDATE bdc_business_source SET updated_at = NOW() WHERE updated_at IS NULL;

-- ============================================================================
-- 22. bdc_ocr_template (OCR模板表) - 按照文档定义修复
-- ============================================================================
-- 文档定义:
--   id=BIGINT PK
--   template_name=VARCHAR(100) 非空
--   division_id=BIGINT FK 非空
--   archive_type=VARCHAR(50) 非空
--   archive_id=BIGINT FK
--   is_public=BOOLEAN
--   status=VARCHAR(20)
--   reference_file_uuid=VARCHAR(100)
--   ocr_model_id=BIGINT FK
--   system_prompt=TEXT
--   user_prompt=TEXT
--   output_schema=JSON 非空
--   current_version=INTEGER
--   parent_id=BIGINT FK
--   created_by=BIGINT FK
--   created_at, updated_at

-- 实际表的问题:
--   - id=UUID (应为 BIGINT)
--   - name=VARCHAR(255) (应为 template_name VARCHAR(100))
--   - 缺少 division_id, archive_id, is_public, reference_file_uuid, ocr_model_id, parent_id
--   - model_name VARCHAR(100) (应为 ocr_model_id FK)

-- 22.1: 重命名 name -> template_name, 添加缺失列
ALTER TABLE bdc_ocr_template RENAME COLUMN name TO template_name;
ALTER TABLE bdc_ocr_template ALTER COLUMN template_name TYPE VARCHAR(100);

-- 22.2: 添加缺失列
ALTER TABLE bdc_ocr_template ADD COLUMN IF NOT EXISTS division_id BIGINT NOT NULL DEFAULT 1;
ALTER TABLE bdc_ocr_template ADD COLUMN IF NOT EXISTS archive_id BIGINT;
ALTER TABLE bdc_ocr_template ADD COLUMN IF NOT EXISTS is_public BOOLEAN DEFAULT FALSE;
ALTER TABLE bdc_ocr_template ADD COLUMN IF NOT EXISTS reference_file_uuid VARCHAR(100);
ALTER TABLE bdc_ocr_template ADD COLUMN IF NOT EXISTS ocr_model_id BIGINT;
ALTER TABLE bdc_ocr_template ADD COLUMN IF NOT EXISTS parent_id BIGINT;
ALTER TABLE bdc_ocr_template ADD COLUMN IF NOT EXISTS created_by BIGINT;
ALTER TABLE bdc_ocr_template ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW();

-- 22.3: 删除不需要的列
ALTER TABLE bdc_ocr_template DROP COLUMN IF EXISTS model_name;

-- 22.4: 处理 UUID -> BIGINT 主键转换（复杂，需要重建）
-- 由于 UUID 到 BIGINT 转换会导致数据丢失，我们采用重建表方式
-- 步骤 1: 创建临时表
CREATE TABLE bdc_ocr_template_new (
    id BIGSERIAL PRIMARY KEY,
    template_name VARCHAR(100) NOT NULL,
    division_id BIGINT NOT NULL DEFAULT 1,
    archive_type VARCHAR(50) NOT NULL,
    archive_id BIGINT,
    is_public BOOLEAN DEFAULT FALSE,
    status VARCHAR(20) DEFAULT 'DRAFT',
    reference_file_uuid VARCHAR(100),
    ocr_model_id BIGINT,
    system_prompt TEXT,
    user_prompt TEXT,
    output_schema JSON NOT NULL,
    current_version INTEGER DEFAULT 1,
    parent_id BIGINT,
    created_by BIGINT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    is_deleted BOOLEAN DEFAULT FALSE,
    deleted_at TIMESTAMP WITH TIME ZONE
);

-- 步骤 2: 复制数据
INSERT INTO bdc_ocr_template_new (template_name, division_id, archive_type, archive_id, is_public, status, reference_file_uuid, ocr_model_id, system_prompt, user_prompt, output_schema, current_version, parent_id, created_by, created_at, updated_at, is_deleted, deleted_at)
SELECT
    template_name,
    1 AS division_id,  -- 临时设为1
    archive_type,
    NULL AS archive_id,
    FALSE AS is_public,
    status,
    NULL AS reference_file_uuid,
    NULL AS ocr_model_id,
    system_prompt,
    user_prompt,
    COALESCE(output_schema, '{}'::json) AS output_schema,
    current_version,
    NULL AS parent_id,
    NULL AS created_by,
    created_at,
    COALESCE(updated_at, NOW()) AS updated_at,
    is_deleted,
    deleted_at
FROM bdc_ocr_template;

-- 步骤 3: 交换表名
DROP TABLE bdc_ocr_template;
ALTER TABLE bdc_ocr_template_new RENAME TO bdc_ocr_template;

-- 步骤 4: 重建外键约束
ALTER TABLE bdc_ocr_template ADD CONSTRAINT bdc_ocr_template_division_id_fkey FOREIGN KEY (division_id) REFERENCES bdc_division(id);
ALTER TABLE bdc_ocr_template ADD CONSTRAINT bdc_ocr_template_created_by_fkey FOREIGN KEY (created_by) REFERENCES bdc_user(id);

-- 步骤 5: 创建索引
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_template_division_id ON bdc_ocr_template(division_id);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_template_archive_type ON bdc_ocr_template(archive_type);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_template_status ON bdc_ocr_template(status);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_template_archive_id ON bdc_ocr_template(archive_id);

-- ============================================================================
-- 23. bdc_template_version (模板版本表) - 按照文档定义修复
-- ============================================================================
-- 文档定义:
--   id=BIGINT PK
--   template_id=BIGINT FK
--   version_number=VARCHAR(20)
--   version=INTEGER (版本序号)
--   change_type=VARCHAR(20)
--   change_summary=TEXT
--   change_reason=TEXT
--   snapshot_data=JSON
--   created_by=BIGINT FK
--   created_at
--   is_active=BOOLEAN

-- 实际表的问题:
--   - id=UUID (应为 BIGINT)
--   - 缺少 created_by
--   - version 是 VARCHAR (应为 version_number VARCHAR(20) + version INTEGER)

-- 重建表
CREATE TABLE bdc_template_version_new (
    id BIGSERIAL PRIMARY KEY,
    template_id BIGINT NOT NULL,
    version_number VARCHAR(20) NOT NULL,
    version INTEGER NOT NULL,
    change_type VARCHAR(20),
    change_summary TEXT,
    change_reason TEXT,
    snapshot_data JSON NOT NULL,
    created_by BIGINT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    is_active BOOLEAN DEFAULT FALSE
);

INSERT INTO bdc_template_version_new (template_id, version_number, version, change_type, change_summary, change_reason, snapshot_data, created_by, created_at, is_active)
SELECT
    1 AS template_id,  -- 临时
    version,
    1 AS version,
    change_type,
    change_description AS change_summary,
    NULL AS change_reason,
    COALESCE(output_schema, '{}'::json) AS snapshot_data,
    NULL AS created_by,
    created_at,
    is_active
FROM bdc_template_version;

DROP TABLE bdc_template_version;
ALTER TABLE bdc_template_version_new RENAME TO bdc_template_version;

-- 重建外键
ALTER TABLE bdc_template_version ADD CONSTRAINT bdc_template_version_template_id_fkey FOREIGN KEY (template_id) REFERENCES bdc_ocr_template(id);
ALTER TABLE bdc_template_version ADD CONSTRAINT bdc_template_version_created_by_fkey FOREIGN KEY (created_by) REFERENCES bdc_user(id);

-- 重建索引
CREATE UNIQUE INDEX IF NOT EXISTS idx_bdc_template_version_template_version ON bdc_template_version(template_id, version);
CREATE INDEX IF NOT EXISTS idx_bdc_template_version_template_id ON bdc_template_version(template_id);
CREATE INDEX IF NOT EXISTS idx_bdc_template_version_is_active ON bdc_template_version(is_active);

-- ============================================================================
-- 24. bdc_template_field (模板字段配置表) - 按照文档定义修复
-- ============================================================================
-- 文档定义:
--   id=BIGINT PK
--   version_id=BIGINT FK
--   business_field_id=BIGINT FK
--   field_priority=INTEGER
--   archive_type_priority=INTEGER
--   is_required=BOOLEAN
--   sort_order=INTEGER
--   created_at, updated_at

-- 实际表的问题:
--   - id=UUID (应为 BIGINT)
--   - business_field_id=VARCHAR(100) (应为 BIGINT FK)
--   - 缺少 is_required, sort_order

CREATE TABLE bdc_template_field_new (
    id BIGSERIAL PRIMARY KEY,
    version_id BIGINT NOT NULL,
    business_field_id BIGINT NOT NULL,
    field_priority INTEGER DEFAULT 0,
    archive_type_priority INTEGER DEFAULT 0,
    is_required BOOLEAN DEFAULT FALSE,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

INSERT INTO bdc_template_field_new (version_id, business_field_id, field_priority, archive_type_priority, created_at, updated_at)
SELECT
    1 AS version_id,  -- 临时
    1 AS business_field_id,  -- 临时
    COALESCE(field_priority, 0) AS field_priority,
    COALESCE(archive_type_priority, 0) AS archive_type_priority,
    created_at,
    COALESCE(updated_at, NOW()) AS updated_at
FROM bdc_template_field;

DROP TABLE bdc_template_field;
ALTER TABLE bdc_template_field_new RENAME TO bdc_template_field;

-- 重建外键
ALTER TABLE bdc_template_field ADD CONSTRAINT bdc_template_field_version_id_fkey FOREIGN KEY (version_id) REFERENCES bdc_template_version(id);

-- 重建索引
CREATE UNIQUE INDEX IF NOT EXISTS idx_bdc_template_field_version_business ON bdc_template_field(version_id, business_field_id);
CREATE INDEX IF NOT EXISTS idx_bdc_template_field_version_id ON bdc_template_field(version_id);
CREATE INDEX IF NOT EXISTS idx_bdc_template_field_business_field_id ON bdc_template_field(business_field_id);

-- ============================================================================
-- 25. bdc_ocr_return_field (OCR返回字段配置表) - 按照文档定义修复
-- ============================================================================
-- 文档定义:
--   id=BIGINT PK
--   template_field_id=BIGINT FK
--   field_label=VARCHAR(100) 非空
--   field_name=VARCHAR(100) 非空
--   json_key=VARCHAR(100)
--   priority=INTEGER
--   description=TEXT
--   sort_order=INTEGER
--   created_at, updated_at

-- 实际表的问题:
--   - id=UUID (应为 BIGINT)
--   - 缺少 field_name, description, sort_order

CREATE TABLE bdc_ocr_return_field_new (
    id BIGSERIAL PRIMARY KEY,
    template_field_id BIGINT NOT NULL,
    field_label VARCHAR(100) NOT NULL,
    field_name VARCHAR(100) NOT NULL,
    json_key VARCHAR(100),
    priority INTEGER,
    description TEXT,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 迁移数据
INSERT INTO bdc_ocr_return_field_new (template_field_id, field_label, field_name, json_key, priority, created_at, updated_at)
SELECT
    1 AS template_field_id,  -- 临时
    COALESCE(label, 'unknown') AS field_label,
    COALESCE(json_key, label) AS field_name,  -- json_key 成为 field_name
    json_key,  -- 保存原 json_key
    COALESCE(priority, 0) AS priority,
    created_at,
    updated_at
FROM bdc_ocr_return_field;

DROP TABLE bdc_ocr_return_field;
ALTER TABLE bdc_ocr_return_field_new RENAME TO bdc_ocr_return_field;

-- 重建外键
ALTER TABLE bdc_ocr_return_field ADD CONSTRAINT bdc_ocr_return_field_template_field_id_fkey FOREIGN KEY (template_field_id) REFERENCES bdc_template_field(id);

-- 重建索引
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_return_field_template_field_id ON bdc_ocr_return_field(template_field_id);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_return_field_priority ON bdc_ocr_return_field(priority);

-- ============================================================================
-- 26. bdc_template_validation (模板验证记录表) - 按照文档定义修复
-- ============================================================================
-- 文档定义:
--   id=BIGINT PK
--   template_id=BIGINT FK
--   archive_id=BIGINT FK
--   division_id=BIGINT FK
--   status=VARCHAR(20)
--   ocr_result_json=JSON
--   mapped_result_json=JSON
--   satisfaction_rating=VARCHAR(20)
--   satisfaction_feedback=TEXT
--   validated_by=BIGINT FK
--   validated_at=TIMESTAMP TZ
--   created_by=BIGINT FK
--   created_at, updated_at

-- 实际表的问题:
--   - id=UUID (应为 BIGINT)
--   - 缺少 division_id, mapped_result_json, validated_at, created_by

CREATE TABLE bdc_template_validation_new (
    id BIGSERIAL PRIMARY KEY,
    template_id BIGINT,
    archive_id BIGINT NOT NULL,
    division_id BIGINT NOT NULL,
    status VARCHAR(20) DEFAULT 'PENDING',
    progress DOUBLE PRECISION DEFAULT 0,
    ocr_result_json JSON,
    mapped_result_json JSON,
    satisfaction_rating VARCHAR(20),
    satisfaction_feedback VARCHAR(1000),
    validated_by BIGINT,
    validated_at TIMESTAMP WITH TIME ZONE,
    created_by BIGINT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    is_deleted BOOLEAN DEFAULT FALSE,
    deleted_at TIMESTAMP WITH TIME ZONE
);

-- 迁移数据
INSERT INTO bdc_template_validation_new (template_id, archive_id, division_id, status, progress, ocr_result_json, satisfaction_rating, satisfaction_feedback, validated_by, created_at, updated_at, is_deleted, deleted_at)
SELECT
    NULL AS template_id,  -- 临时
    COALESCE(archive_id, 1) AS archive_id,
    1 AS division_id,  -- 临时
    COALESCE(status, 'PENDING') AS status,
    COALESCE(progress, 0) AS progress,
    ocr_result_json,
    satisfaction_rating,
    satisfaction_feedback,
    validated_by,
    created_at,
    COALESCE(updated_at, NOW()) AS updated_at,
    is_deleted,
    deleted_at
FROM bdc_template_validation;

DROP TABLE bdc_template_validation;
ALTER TABLE bdc_template_validation_new RENAME TO bdc_template_validation;

-- 重建外键
ALTER TABLE bdc_template_validation ADD CONSTRAINT bdc_template_validation_template_id_fkey FOREIGN KEY (template_id) REFERENCES bdc_ocr_template(id);
ALTER TABLE bdc_template_validation ADD CONSTRAINT bdc_template_validation_validated_by_fkey FOREIGN KEY (validated_by) REFERENCES bdc_user(id);

-- 重建索引
CREATE INDEX IF NOT EXISTS idx_bdc_template_validation_template_id ON bdc_template_validation(template_id);
CREATE INDEX IF NOT EXISTS idx_bdc_template_validation_archive_id ON bdc_template_validation(archive_id);
CREATE INDEX IF NOT EXISTS idx_bdc_template_validation_status ON bdc_template_validation(status);

-- ============================================================================
-- 27. bdc_ocr_task (OCR任务表) - 按照文档定义修复
-- ============================================================================
-- 文档定义:
--   id=BIGINT PK
--   task_no=VARCHAR(50) UNIQUE
--   division_id=BIGINT FK
--   task_type=VARCHAR(20)
--   task_mode=VARCHAR(20)
--   business_id=VARCHAR(100)
--   batch_id=BIGINT FK
--   archive_type=VARCHAR(50)
--   template_id=BIGINT FK
--   template_version_id=BIGINT FK
--   total_count, completed_count, success_count, failed_count, cancelled_count=INTEGER
--   status, priority, speed_limit=INTEGER
--   scheduled_at, started_at, completed_at=TIMESTAMP TZ
--   created_by=BIGINT FK
--   created_at, updated_at

-- 实际表的问题:
--   - id=UUID (应为 BIGINT)
--   - 缺少 task_no, division_id, task_mode, business_id, template_version_id, success_count, cancelled_count, speed_limit, scheduled_at
--   - batch_id=UUID (应为 BIGINT FK)
--   - priority=VARCHAR(20) (应为 INTEGER)

CREATE TABLE bdc_ocr_task_new (
    id BIGSERIAL PRIMARY KEY,
    task_no VARCHAR(50) NOT NULL,
    division_id BIGINT NOT NULL,
    task_type VARCHAR(20) NOT NULL,
    task_mode VARCHAR(20) NOT NULL DEFAULT 'MANUAL',
    business_id VARCHAR(100),
    batch_id BIGINT,
    archive_type VARCHAR(50),
    template_id BIGINT,
    template_version_id BIGINT,
    total_count INTEGER DEFAULT 0,
    completed_count INTEGER DEFAULT 0,
    success_count INTEGER DEFAULT 0,
    failed_count INTEGER DEFAULT 0,
    cancelled_count INTEGER DEFAULT 0,
    status VARCHAR(20) DEFAULT 'PENDING',
    progress NUMERIC(5,2) DEFAULT 0,
    priority INTEGER DEFAULT 0,
    speed_limit INTEGER,
    scheduled_at TIMESTAMP WITH TIME ZONE,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_by BIGINT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    is_deleted BOOLEAN DEFAULT FALSE,
    deleted_at TIMESTAMP WITH TIME ZONE,
    description VARCHAR(500)
);

-- 生成 task_no
WITH tasks AS (
    SELECT ROW_NUMBER() OVER (ORDER BY created_at) as rn, *
    FROM bdc_ocr_task
)
INSERT INTO bdc_ocr_task_new (
    division_id, task_type, task_mode, total_count, completed_count,
    failed_count, status, progress, created_at, updated_at, is_deleted,
    description, task_no
)
SELECT
    1 AS division_id,  -- 临时
    COALESCE(task_type, 'BATCH') AS task_type,
    'MANUAL' AS task_mode,
    COALESCE(total_count, 0) AS total_count,
    COALESCE(completed_count, 0) AS completed_count,
    COALESCE(failed_count, 0) AS failed_count,
    COALESCE(status, 'PENDING') AS status,
    COALESCE(progress, 0) AS progress,
    created_at,
    COALESCE(updated_at, NOW()) AS updated_at,
    is_deleted,
    COALESCE(description, '') AS description,
    'OCR_' || rn::text AS task_no
FROM bdc_ocr_task;

DROP TABLE bdc_ocr_task;
ALTER TABLE bdc_ocr_task_new RENAME TO bdc_ocr_task;

-- 重建外键
ALTER TABLE bdc_ocr_task ADD CONSTRAINT bdc_ocr_task_created_by_fkey FOREIGN KEY (created_by) REFERENCES bdc_user(id);

-- 重建索引
CREATE UNIQUE INDEX IF NOT EXISTS idx_bdc_ocr_task_task_no ON bdc_ocr_task(task_no);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_task_division_id ON bdc_ocr_task(division_id);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_task_status ON bdc_ocr_task(status);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_task_batch_id ON bdc_ocr_task(batch_id);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_task_template_version_id ON bdc_ocr_task(template_version_id);

-- ============================================================================
-- 28. bdc_ocr_subtask (OCR子任务表) - 按照文档定义修复
-- ============================================================================
-- 文档定义:
--   id=BIGINT PK
--   task_id=BIGINT FK
--   subtask_no=VARCHAR(50) UNIQUE
--   business_id=VARCHAR(100)
--   archive_id=BIGINT FK
--   archive_type=VARCHAR(50)
--   template_version_id=BIGINT FK
--   file_uuids=TEXT
--   page_count=INTEGER
--   status, queue_name, error_message
--   retry_count, max_retry, processing_time=INTEGER
--   queued_at, started_at, completed_at=TIMESTAMP TZ
--   created_at, updated_at

-- 实际表的问题:
--   - id=UUID (应为 BIGINT)
--   - 缺少 subtask_no, business_id, file_uuids, page_count, max_retry, queued_at

CREATE TABLE bdc_ocr_subtask_new (
    id BIGSERIAL PRIMARY KEY,
    task_id BIGINT NOT NULL,
    subtask_no VARCHAR(50) NOT NULL,
    business_id VARCHAR(100) NOT NULL,
    archive_id BIGINT,
    archive_type VARCHAR(50) NOT NULL,
    template_version_id BIGINT,
    file_uuids TEXT,
    page_count INTEGER DEFAULT 0,
    status VARCHAR(20) DEFAULT 'PENDING',
    retry_count INTEGER DEFAULT 0,
    max_retry INTEGER DEFAULT 3,
    error_message VARCHAR(500),
    queue_name VARCHAR(100),
    queued_at TIMESTAMP WITH TIME ZONE,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    processing_time_ms INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    is_deleted BOOLEAN DEFAULT FALSE,
    deleted_at TIMESTAMP WITH TIME ZONE,
    message_id VARCHAR(100)
);

-- 迁移数据
WITH subtasks AS (
    SELECT ROW_NUMBER() OVER (ORDER BY created_at) as rn, *
    FROM bdc_ocr_subtask
)
INSERT INTO bdc_ocr_subtask_new (
    task_id, status, retry_count, error_message, queue_name, started_at, completed_at,
    processing_time_ms, created_at, updated_at, is_deleted, message_id,
    subtask_no, business_id, archive_type
)
SELECT
    1 AS task_id,  -- 临时
    COALESCE(status, 'PENDING') AS status,
    COALESCE(retry_count, 0) AS retry_count,
    error_message,
    queue_name,
    started_at,
    completed_at,
    processing_time_ms,
    created_at,
    COALESCE(updated_at, NOW()) AS updated_at,
    is_deleted,
    message_id,
    'SUB_' || rn::text AS subtask_no,
    'BUS_' || rn::text AS business_id,  -- 临时
    'MAINTENANCE_CONTRACT' AS archive_type  -- 临时
FROM bdc_ocr_subtask;

DROP TABLE bdc_ocr_subtask;
ALTER TABLE bdc_ocr_subtask_new RENAME TO bdc_ocr_subtask;

-- 重建外键
ALTER TABLE bdc_ocr_subtask ADD CONSTRAINT bdc_ocr_subtask_task_id_fkey FOREIGN KEY (task_id) REFERENCES bdc_ocr_task(id);

-- 重建索引
CREATE UNIQUE INDEX IF NOT EXISTS idx_bdc_ocr_subtask_subtask_no ON bdc_ocr_subtask(subtask_no);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_subtask_task_id ON bdc_ocr_subtask(task_id);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_subtask_business_id ON bdc_ocr_subtask(business_id);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_subtask_status ON bdc_ocr_subtask(status);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_subtask_queue_name ON bdc_ocr_subtask(queue_name);

-- ============================================================================
-- 29. bdc_ocr_result (OCR结果表) - 按照文档定义修复
-- ============================================================================
-- 文档定义:
--   id=BIGINT PK
--   subtask_id=BIGINT FK
--   business_id, business_type, archive_type, archive_code=VARCHAR
--   division_id=BIGINT FK
--   archive_id=BIGINT FK
--   archive_file_uuids=TEXT
--   template_version_id=BIGINT FK
--   ocr_result_json=JSON
--   field_name, field_value, field_source
--   field_priority, field_bbox, field_page
--   audit_user_id, audit_status, audit_at
--   is_synced, synced_at, sync_fail_reason
--   version
--   created_at, updated_at

-- 实际表的问题:
--   - id=UUID (应为 BIGINT)
--   - 缺少 business_id, business_type, division_id, archive_id, archive_type, archive_code, template_version_id, archive_file_uuids, field_page, audit_user_id, audit_status, audit_at, is_synced, version

CREATE TABLE bdc_ocr_result_new (
    id BIGSERIAL PRIMARY KEY,
    subtask_id BIGINT NOT NULL,
    business_id VARCHAR(100) NOT NULL,
    business_type VARCHAR(50) NOT NULL,
    division_id BIGINT NOT NULL,
    archive_id BIGINT,
    archive_type VARCHAR(50) NOT NULL,
    archive_file_uuids TEXT,
    archive_code VARCHAR(100),
    template_version_id BIGINT,
    ocr_result_json JSON NOT NULL,
    field_name VARCHAR(100) NOT NULL,
    field_value TEXT,
    field_source VARCHAR(100),
    field_priority INTEGER,
    field_bbox JSON,
    field_page INTEGER,
    audit_user_id BIGINT,
    audit_status VARCHAR(20),
    audit_passed BOOLEAN,
    audit_reject_reason TEXT,
    audit_at TIMESTAMP WITH TIME ZONE,
    is_synced BOOLEAN DEFAULT FALSE,
    synced_at TIMESTAMP WITH TIME ZONE,
    sync_fail_reason TEXT,
    version INTEGER DEFAULT 1,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    confidence DOUBLE PRECISION,
    source_field_id VARCHAR(100)
);

-- 迁移数据（简化版）
INSERT INTO bdc_ocr_result_new (
    subtask_id, field_name, field_value, field_bbox, confidence, source_field_id,
    created_at, updated_at, business_id, business_type, division_id, archive_type, ocr_result_json
)
SELECT
    1 AS subtask_id,  -- 临时
    COALESCE(field_name, 'unknown') AS field_name,
    field_value,
    field_bbox,
    confidence,
    source_field_id,
    created_at,
    COALESCE(updated_at, NOW()) AS updated_at,
    'BUS_UNKNOWN' AS business_id,  -- 临时
    'MAINTENANCE' AS business_type,  -- 临时
    1 AS division_id,  -- 临时
    'MAINTENANCE_CONTRACT' AS archive_type,  -- 临时
    '{}'::json AS ocr_result_json  -- 临时
FROM bdc_ocr_result;

DROP TABLE bdc_ocr_result;
ALTER TABLE bdc_ocr_result_new RENAME TO bdc_ocr_result;

-- 重建外键
ALTER TABLE bdc_ocr_result ADD CONSTRAINT bdc_ocr_result_subtask_id_fkey FOREIGN KEY (subtask_id) REFERENCES bdc_ocr_subtask(id);

-- 重建索引
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_result_subtask_id ON bdc_ocr_result(subtask_id);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_result_business_id ON bdc_ocr_result(business_id);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_result_division_id ON bdc_ocr_result(division_id);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_result_archive_id ON bdc_ocr_result(archive_id);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_result_field_name ON bdc_ocr_result(field_name);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_result_audit_status ON bdc_ocr_result(audit_status);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_result_is_synced ON bdc_ocr_result(is_synced);

-- ============================================================================
-- 30. bdc_field_conflict (字段冲突记录表) - 按照文档定义修复
-- ============================================================================
-- 文档定义:
--   id=BIGINT PK
--   subtask_id=BIGINT FK
--   business_id, field_name
--   conflict_values=JSON
--   selected_value, selected_source, select_reason
--   manual_override, override_user_id
--   audit_log=JSON
--   created_at, updated_at

-- 实际表的问题:
--   - id=UUID (应为 BIGINT)
--   - 缺少 subtask_id, audit_log, override_user_id

CREATE TABLE bdc_field_conflict_new (
    id BIGSERIAL PRIMARY KEY,
    subtask_id BIGINT,
    business_id VARCHAR(100) NOT NULL,
    division_id BIGINT NOT NULL,
    field_name VARCHAR(100) NOT NULL,
    conflict_values JSON NOT NULL,
    selected_value TEXT NOT NULL,
    selected_source VARCHAR(100),
    select_reason VARCHAR(50),
    manual_override BOOLEAN DEFAULT FALSE,
    override_user_id BIGINT,
    audit_log JSON,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 迁移数据
INSERT INTO bdc_field_conflict_new (
    field_name, conflict_values, selected_value, resolution, created_at, updated_at,
    business_id, division_id
)
SELECT
    COALESCE(field_name, 'unknown') AS field_name,
    conflict_values,
    COALESCE(resolved_value, '') AS selected_value,
    resolution AS select_reason,
    created_at,
    COALESCE(updated_at, NOW()) AS updated_at,
    'BUS_UNKNOWN' AS business_id,  -- 临时
    1 AS division_id  -- 临时
FROM bdc_field_conflict;

DROP TABLE bdc_field_conflict;
ALTER TABLE bdc_field_conflict_new RENAME TO bdc_field_conflict;

-- 重建外键
ALTER TABLE bdc_field_conflict ADD CONSTRAINT bdc_field_conflict_subtask_id_fkey FOREIGN KEY (subtask_id) REFERENCES bdc_ocr_subtask(id);

-- 重建索引
CREATE INDEX IF NOT EXISTS idx_bdc_field_conflict_subtask_id ON bdc_field_conflict(subtask_id);
CREATE INDEX IF NOT EXISTS idx_bdc_field_conflict_business_id ON bdc_field_conflict(business_id);
CREATE INDEX IF NOT EXISTS idx_bdc_field_conflict_field_name ON bdc_field_conflict(field_name);
CREATE INDEX IF NOT EXISTS idx_bdc_field_conflict_division_id ON bdc_field_conflict(division_id);

-- ============================================================================
-- 31. 创建缺失的历史表
-- ============================================================================

-- bdc_ocr_task_his (OCR历史任务表)
CREATE TABLE IF NOT EXISTS bdc_ocr_task_his (
    id BIGINT NOT NULL,
    original_task_id BIGINT NOT NULL,
    task_no VARCHAR(50) NOT NULL,
    division_id BIGINT NOT NULL,
    task_type VARCHAR(20) NOT NULL,
    task_mode VARCHAR(20) NOT NULL,
    business_id VARCHAR(100),
    batch_id BIGINT,
    archive_type VARCHAR(50),
    template_id BIGINT,
    template_version_id BIGINT,
    total_count INTEGER DEFAULT 0,
    completed_count INTEGER DEFAULT 0,
    success_count INTEGER DEFAULT 0,
    failed_count INTEGER DEFAULT 0,
    cancelled_count INTEGER DEFAULT 0,
    status VARCHAR(20),
    progress NUMERIC(5,2) DEFAULT 0,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_by BIGINT,
    created_at TIMESTAMP WITH TIME ZONE,
    archived_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    PRIMARY KEY (id)
);

CREATE INDEX IF NOT EXISTS idx_bdc_ocr_task_his_division_id ON bdc_ocr_task_his(division_id);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_task_his_archived_at ON bdc_ocr_task_his(archived_at);

-- bdc_ocr_subtask_his (OCR历史子任务表)
CREATE TABLE IF NOT EXISTS bdc_ocr_subtask_his (
    id BIGINT NOT NULL,
    original_subtask_id BIGINT NOT NULL,
    task_id BIGINT NOT NULL,
    subtask_no VARCHAR(50) NOT NULL,
    business_id VARCHAR(100) NOT NULL,
    archive_id BIGINT,
    archive_type VARCHAR(50) NOT NULL,
    template_version_id BIGINT,
    file_uuids TEXT,
    page_count INTEGER DEFAULT 0,
    status VARCHAR(20),
    retry_count INTEGER DEFAULT 0,
    error_message TEXT,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    processing_time INTEGER,
    created_at TIMESTAMP WITH TIME ZONE,
    archived_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    PRIMARY KEY (id)
);

CREATE INDEX IF NOT EXISTS idx_bdc_ocr_subtask_his_task_id ON bdc_ocr_subtask_his(task_id);
CREATE INDEX IF NOT EXISTS idx_bdc_ocr_subtask_his_archived_at ON bdc_ocr_subtask_his(archived_at);

-- ============================================================================
-- 结束阶段：恢复外键约束检查
-- ============================================================================
SET session_replication_role = DEFAULT;

-- 更新序列的当前值
SELECT setval('bdc_role_id_seq', COALESCE(MAX(id), 0)) FROM bdc_role;
SELECT setval('bdc_permission_id_seq', COALESCE(MAX(id), 0)) FROM bdc_permission;
SELECT setval('bdc_menu_id_seq', COALESCE(MAX(id), 0)) FROM bdc_menu;
SELECT setval('bdc_user_division_id_seq', COALESCE(MAX(id), 0)) FROM bdc_user_division;
SELECT setval('bdc_role_permission_id_seq', COALESCE(MAX(id), 0)) FROM bdc_role_permission;
SELECT setval('bdc_role_menu_id_seq', COALESCE(MAX(id), 0)) FROM bdc_role_menu;
SELECT setval('bdc_business_field_id_seq', COALESCE(MAX(id), 0)) FROM bdc_business_field;
SELECT setval('bdc_archive_type_id_seq', COALESCE(MAX(id), 0)) FROM bdc_archive_type;
SELECT setval('bdc_data_source_id_seq', COALESCE(MAX(id), 0)) FROM bdc_data_source;
SELECT setval('bdc_data_source_sql_id_seq', COALESCE(MAX(id), 0)) FROM bdc_data_source_sql;
SELECT setval('bdc_prompt_template_id_seq', COALESCE(MAX(id), 0)) FROM bdc_prompt_template;
SELECT setval('bdc_ocr_model_id_seq', COALESCE(MAX(id), 0)) FROM bdc_ocr_model;
SELECT setval('bdc_interface_config_id_seq', COALESCE(MAX(id), 0)) FROM bdc_interface_config;
SELECT setval('bdc_system_param_id_seq', COALESCE(MAX(id), 0)) FROM bdc_system_param;
SELECT setval('bdc_audit_log_id_seq', COALESCE(MAX(id), 0)) FROM bdc_audit_log;

COMMIT;

-- ============================================================================
-- 验证查询
-- ============================================================================
SELECT 'Migration completed. Verifying table structures...' as status;

-- 验证序列
SELECT 'Sequence status:' as info;
SELECT sequence_name, last_value FROM pg_sequences WHERE schemaname = 'public';

-- 验证主键
SELECT 'Primary keys:' as info;
SELECT conname, conrelid::regclass as table_name
FROM pg_constraint
WHERE contype = 'p' AND connamespace = 'public'::regnamespace;

-- 验证外键
SELECT 'Foreign keys:' as info;
SELECT conname, conrelid::regclass as table_name
FROM pg_constraint
WHERE contype = 'f' AND connamespace = 'public'::regnamespace;

-- 验证索引数量
SELECT 'Indexes count by table:' as info;
SELECT relname as table_name, COUNT(*) as index_count
FROM pg_index i
JOIN pg_class c ON i.indrelid = c.oid
WHERE c.relnamespace = 'public'::regnamespace AND c.relkind = 'r'
GROUP BY relname
ORDER BY index_count DESC;
