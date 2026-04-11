-- ============================================================================
-- BDC-AIOP OCR相关表结构严格按照文档重建
-- 文档: docs/04-data-model/data-governance-tables.md
-- 执行时间: 2026-03-25
-- ============================================================================

BEGIN;

-- ============================================================================
-- 准备阶段：禁用外键约束检查
-- ============================================================================
SET session_replication_role = replica;

-- ============================================================================
-- 1. 备份现有数据（只保留结构）
-- ============================================================================
CREATE TEMP TABLE temp_task_backup AS SELECT * FROM bdc_ocr_task;
CREATE TEMP TABLE temp_subtask_backup AS SELECT * FROM bdc_ocr_subtask;
CREATE TEMP TABLE temp_result_backup AS SELECT * FROM bdc_ocr_result;
CREATE TEMP TABLE temp_conflict_backup AS SELECT * FROM bdc_field_conflict;
CREATE TEMP TABLE temp_validation_backup AS SELECT * FROM bdc_template_validation;

-- ============================================================================
-- 2. 重建 bdc_ocr_result (严格按照文档)
-- ============================================================================
DROP TABLE IF EXISTS bdc_ocr_result CASCADE;

CREATE TABLE bdc_ocr_result (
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
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 重建索引
CREATE INDEX idx_ocr_result_subtask ON bdc_ocr_result(subtask_id);
CREATE INDEX idx_ocr_result_business ON bdc_ocr_result(business_id);
CREATE INDEX idx_ocr_result_division ON bdc_ocr_result(division_id);
CREATE INDEX idx_ocr_result_archive ON bdc_ocr_result(archive_id);
CREATE INDEX idx_ocr_result_field ON bdc_ocr_result(field_name);
CREATE INDEX idx_ocr_result_audit ON bdc_ocr_result(audit_status);
CREATE INDEX idx_ocr_result_sync ON bdc_ocr_result(is_synced);

-- ============================================================================
-- 3. 重建 bdc_field_conflict (严格按照文档)
-- ============================================================================
DROP TABLE IF EXISTS bdc_field_conflict CASCADE;

CREATE TABLE bdc_field_conflict (
    id BIGSERIAL PRIMARY KEY,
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

-- 重建索引
CREATE INDEX idx_conflict_business ON bdc_field_conflict(business_id);
CREATE INDEX idx_conflict_field ON bdc_field_conflict(field_name);
CREATE INDEX idx_conflict_division ON bdc_field_conflict(division_id);

-- ============================================================================
-- 4. 重建 bdc_ocr_subtask (严格按照文档)
-- ============================================================================
DROP TABLE IF EXISTS bdc_ocr_subtask CASCADE;

CREATE TABLE bdc_ocr_subtask (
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
    error_message TEXT,
    queue_name VARCHAR(100),
    queued_at TIMESTAMP WITH TIME ZONE,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    processing_time INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 重建索引和约束
CREATE UNIQUE INDEX uk_subtask_no ON bdc_ocr_subtask(subtask_no);
CREATE INDEX idx_subtask_task ON bdc_ocr_subtask(task_id);
CREATE INDEX idx_subtask_business ON bdc_ocr_subtask(business_id);
CREATE INDEX idx_subtask_status ON bdc_ocr_subtask(status);
CREATE INDEX idx_subtask_queue ON bdc_ocr_subtask(queue_name);

-- 添加外键约束
ALTER TABLE bdc_ocr_subtask ADD CONSTRAINT fk_subtask_task
    FOREIGN KEY (task_id) REFERENCES bdc_ocr_task(id);

-- ============================================================================
-- 5. 重建 bdc_ocr_task (严格按照文档)
-- ============================================================================
DROP TABLE IF EXISTS bdc_ocr_task CASCADE;

CREATE TABLE bdc_ocr_task (
    id BIGSERIAL PRIMARY KEY,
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
    status VARCHAR(20) DEFAULT 'PENDING',
    progress NUMERIC(5,2) DEFAULT 0,
    priority INTEGER DEFAULT 0,
    speed_limit INTEGER,
    scheduled_at TIMESTAMP WITH TIME ZONE,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_by BIGINT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 重建索引
CREATE UNIQUE INDEX uk_task_no ON bdc_ocr_task(task_no);
CREATE INDEX idx_task_division ON bdc_ocr_task(division_id);
CREATE INDEX idx_task_status ON bdc_ocr_task(status);
CREATE INDEX idx_task_batch ON bdc_ocr_task(batch_id);
CREATE INDEX idx_task_template_version ON bdc_ocr_task(template_version_id);

-- 重建外键约束
ALTER TABLE bdc_ocr_task ADD CONSTRAINT fk_task_created_by
    FOREIGN KEY (created_by) REFERENCES bdc_user(id);

-- ============================================================================
-- 6. 重建 bdc_template_validation (严格按照文档)
-- ============================================================================
DROP TABLE IF EXISTS bdc_template_validation CASCADE;

CREATE TABLE bdc_template_validation (
    id BIGSERIAL PRIMARY KEY,
    template_id BIGINT,
    archive_id BIGINT NOT NULL,
    division_id BIGINT NOT NULL,
    status VARCHAR(20) DEFAULT 'PENDING',
    ocr_result_json JSON,
    mapped_result_json JSON,
    satisfaction_rating VARCHAR(20),
    satisfaction_feedback TEXT,
    validated_by BIGINT,
    validated_at TIMESTAMP WITH TIME ZONE,
    created_by BIGINT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 重建索引
CREATE INDEX idx_validation_template ON bdc_template_validation(template_id);
CREATE INDEX idx_validation_archive ON bdc_template_validation(archive_id);
CREATE INDEX idx_validation_status ON bdc_template_validation(status);

-- 重建外键约束
ALTER TABLE bdc_template_validation ADD CONSTRAINT fk_validation_template
    FOREIGN KEY (template_id) REFERENCES bdc_ocr_template(id);
ALTER TABLE bdc_template_validation ADD CONSTRAINT fk_validation_validated_by
    FOREIGN KEY (validated_by) REFERENCES bdc_user(id);
ALTER TABLE bdc_template_validation ADD CONSTRAINT fk_validation_created_by
    FOREIGN KEY (created_by) REFERENCES bdc_user(id);

-- ============================================================================
-- 7. 添加 bdc_ocr_result 的外键约束
-- ============================================================================
-- 注意: subtask_id 引用 bdc_ocr_subtask.id, 但 subtask_id 是 BIGINT 而 bdc_ocr_subtask.id 是 BIGSERIAL
-- 它们类型兼容，可以建立外键关系

ALTER TABLE bdc_ocr_result ADD CONSTRAINT fk_result_subtask
    FOREIGN KEY (subtask_id) REFERENCES bdc_ocr_subtask(id);

-- ============================================================================
-- 8. 重建 bdc_ocr_task_his (严格按照文档)
-- ============================================================================
DROP TABLE IF EXISTS bdc_ocr_task_his CASCADE;

CREATE TABLE bdc_ocr_task_his (
    id BIGSERIAL PRIMARY KEY,
    division_id BIGINT,
    task_no VARCHAR(50),
    task_type VARCHAR(20),
    task_mode VARCHAR(20),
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
    archived_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_task_his_division ON bdc_ocr_task_his(division_id);
CREATE INDEX idx_task_his_archived ON bdc_ocr_task_his(archived_at);

-- ============================================================================
-- 9. 重建 bdc_ocr_subtask_his (严格按照文档)
-- ============================================================================
DROP TABLE IF EXISTS bdc_ocr_subtask_his CASCADE;

CREATE TABLE bdc_ocr_subtask_his (
    id BIGSERIAL PRIMARY KEY,
    task_id BIGINT,
    subtask_no VARCHAR(50),
    business_id VARCHAR(100),
    archive_id BIGINT,
    archive_type VARCHAR(50),
    template_version_id BIGINT,
    file_uuids TEXT,
    page_count INTEGER DEFAULT 0,
    status VARCHAR(20) DEFAULT 'PENDING',
    retry_count INTEGER DEFAULT 0,
    max_retry INTEGER DEFAULT 3,
    error_message TEXT,
    queue_name VARCHAR(100),
    queued_at TIMESTAMP WITH TIME ZONE,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    processing_time INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    archived_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_subtask_his_task ON bdc_ocr_subtask_his(task_id);
CREATE INDEX idx_subtask_his_archived ON bdc_ocr_subtask_his(archived_at);

-- ============================================================================
-- 结束阶段
-- ============================================================================
SET session_replication_role = DEFAULT;

COMMIT;

-- ============================================================================
-- 验证结果
-- ============================================================================
SELECT 'OCR table migration completed successfully' AS status;

-- 显示表结构
SELECT table_name, column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'public'
AND table_name IN ('bdc_ocr_task', 'bdc_ocr_subtask', 'bdc_ocr_result', 'bdc_field_conflict', 'bdc_template_validation')
ORDER BY table_name, ordinal_position;
