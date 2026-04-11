-- ============================================================================
-- BDC-AIOP UUID -> BIGINT 迁移脚本 (简化版)
-- 执行时间: 2026-03-25
-- ============================================================================

BEGIN;

SET session_replication_role = replica;

-- ============================================================================
-- 1. 重建 bdc_ocr_template
-- ============================================================================
DROP TABLE IF EXISTS bdc_ocr_template CASCADE;

CREATE TABLE bdc_ocr_template (
    id BIGSERIAL PRIMARY KEY,
    is_deleted BOOLEAN DEFAULT false,
    deleted_at TIMESTAMP WITHOUT TIME ZONE,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW(),
    name VARCHAR(255) NOT NULL,
    archive_type VARCHAR(100) NOT NULL,
    description VARCHAR(500),
    model_name VARCHAR(100) NOT NULL,
    system_prompt TEXT,
    user_prompt TEXT,
    output_schema JSON,
    status VARCHAR(20) DEFAULT 'DRAFT',
    current_version INT DEFAULT 1,
    created_by BIGINT
);

-- ============================================================================
-- 2. 重建 bdc_template_version
-- ============================================================================
DROP TABLE IF EXISTS bdc_template_version CASCADE;

CREATE TABLE bdc_template_version (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW(),
    template_id BIGINT NOT NULL,
    version VARCHAR(20) NOT NULL,
    change_type VARCHAR(20),
    change_description VARCHAR(500),
    is_active BOOLEAN DEFAULT true,
    system_prompt TEXT,
    user_prompt TEXT,
    output_schema JSON
);

ALTER TABLE bdc_template_version ADD CONSTRAINT fk_version_template
    FOREIGN KEY (template_id) REFERENCES bdc_ocr_template(id);

-- ============================================================================
-- 3. 重建 bdc_template_field
-- ============================================================================
DROP TABLE IF EXISTS bdc_template_field CASCADE;

CREATE TABLE bdc_template_field (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW(),
    version_id BIGINT NOT NULL,
    business_field_id VARCHAR(100),
    business_field_name VARCHAR(100),
    field_type VARCHAR(50),
    field_priority INT DEFAULT 0,
    archive_type_priority INT DEFAULT 0,
    description VARCHAR(500),
    enum_values JSON
);

ALTER TABLE bdc_template_field ADD CONSTRAINT fk_field_version
    FOREIGN KEY (version_id) REFERENCES bdc_template_version(id);

-- ============================================================================
-- 4. 重建 bdc_ocr_return_field
-- ============================================================================
DROP TABLE IF EXISTS bdc_ocr_return_field CASCADE;

CREATE TABLE bdc_ocr_return_field (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW(),
    template_field_id BIGINT NOT NULL,
    label VARCHAR(100),
    json_key VARCHAR(50),
    priority INT DEFAULT 0
);

ALTER TABLE bdc_ocr_return_field ADD CONSTRAINT fk_return_field_template_field
    FOREIGN KEY (template_field_id) REFERENCES bdc_template_field(id);

-- ============================================================================
-- 5. 重建 bdc_user_division
-- ============================================================================
DROP TABLE IF EXISTS bdc_user_division CASCADE;

CREATE TABLE bdc_user_division (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    division_id INT NOT NULL,
    role_id INT,
    is_primary BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW()
);

ALTER TABLE bdc_user_division ADD CONSTRAINT fk_user_division_user
    FOREIGN KEY (user_id) REFERENCES bdc_user(id);

SET session_replication_role = DEFAULT;

COMMIT;

-- ============================================================================
-- 验证结果
-- ============================================================================
SELECT 'Migration completed' AS status;

SELECT table_name, column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_schema = 'public'
AND table_name IN ('bdc_ocr_template', 'bdc_template_version', 'bdc_template_field', 'bdc_ocr_return_field', 'bdc_user_division')
ORDER BY table_name, ordinal_position;
