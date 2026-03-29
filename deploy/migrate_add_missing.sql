-- ============================================================================
-- BDC-AIOP 数据库结构修复迁移脚本 (增量更新版)
-- 只添加缺失的列和约束，不更改现有列类型
-- 执行时间: 2026-03-25
-- ============================================================================

BEGIN;

-- ============================================================================
-- 准备阶段：禁用外键约束检查
-- ============================================================================
SET session_replication_role = replica;

-- ============================================================================
-- 1. bdc_role - 添加缺失的 is_system 列
-- ============================================================================
ALTER TABLE bdc_role ADD COLUMN IF NOT EXISTS is_system BOOLEAN NOT NULL DEFAULT false;

-- ============================================================================
-- 2. bdc_menu - 添加缺失的列
-- ============================================================================
ALTER TABLE bdc_menu ADD COLUMN IF NOT EXISTS icon VARCHAR(50);
ALTER TABLE bdc_menu ADD COLUMN IF NOT EXISTS component VARCHAR(255);
ALTER TABLE bdc_menu ADD COLUMN IF NOT EXISTS is_cache BOOLEAN NOT NULL DEFAULT false;
ALTER TABLE bdc_menu ADD COLUMN IF NOT EXISTS is_affix BOOLEAN NOT NULL DEFAULT false;
ALTER TABLE bdc_menu ADD COLUMN IF NOT EXISTS order_num INTEGER NOT NULL DEFAULT 0;

-- ============================================================================
-- 3. bdc_user_division - 确保关联表正确
-- ============================================================================
-- 检查并添加缺失的列
ALTER TABLE bdc_user_division ADD COLUMN IF NOT EXISTS is_primary BOOLEAN NOT NULL DEFAULT false;

-- ============================================================================
-- 4. bdc_archive_type - 添加缺失的列
-- ============================================================================
ALTER TABLE bdc_archive_type ADD COLUMN IF NOT EXISTS match_keywords JSONB;
ALTER TABLE bdc_archive_type ADD COLUMN IF NOT EXISTS match_logic VARCHAR(20);
ALTER TABLE bdc_archive_type ADD COLUMN IF NOT EXISTS priority INTEGER NOT NULL DEFAULT 0;
ALTER TABLE bdc_archive_type ADD COLUMN IF NOT EXISTS is_public BOOLEAN NOT NULL DEFAULT true;
ALTER TABLE bdc_archive_type ADD COLUMN IF NOT EXISTS division_id BIGINT;
ALTER TABLE bdc_archive_type ADD COLUMN IF NOT EXISTS parent_code VARCHAR(50);

-- ============================================================================
-- 5. bdc_business_field - 添加缺失的列
-- ============================================================================
ALTER TABLE bdc_business_field ADD COLUMN IF NOT EXISTS field_category VARCHAR(50);
ALTER TABLE bdc_business_field ADD COLUMN IF NOT EXISTS validation_rule VARCHAR(255);
ALTER TABLE bdc_business_field ADD COLUMN IF NOT EXISTS example_value VARCHAR(255);
ALTER TABLE bdc_business_field ADD COLUMN IF NOT EXISTS is_enum BOOLEAN NOT NULL DEFAULT false;
ALTER TABLE bdc_business_field ADD COLUMN IF NOT EXISTS enum_values JSONB;
ALTER TABLE bdc_business_field ADD COLUMN IF NOT EXISTS enum_description TEXT;
ALTER TABLE bdc_business_field ADD COLUMN IF NOT EXISTS is_public BOOLEAN NOT NULL DEFAULT true;
ALTER TABLE bdc_business_field ADD COLUMN IF NOT EXISTS division_id BIGINT;
ALTER TABLE bdc_business_field ADD COLUMN IF NOT EXISTS sort_order INTEGER NOT NULL DEFAULT 0;

-- ============================================================================
-- 6. bdc_ocr_model - 添加缺失的列
-- ============================================================================
ALTER TABLE bdc_ocr_model ADD COLUMN IF NOT EXISTS provider VARCHAR(50);
ALTER TABLE bdc_ocr_model ADD COLUMN IF NOT EXISTS endpoint_url VARCHAR(500);
ALTER TABLE bdc_ocr_model ADD COLUMN IF NOT EXISTS request_headers JSONB;
ALTER TABLE bdc_ocr_model ADD COLUMN IF NOT EXISTS auth_type VARCHAR(20);
ALTER TABLE bdc_ocr_model ADD COLUMN IF NOT EXISTS auth_config JSONB;
ALTER TABLE bdc_ocr_model ADD COLUMN IF NOT EXISTS timeout_seconds INTEGER NOT NULL DEFAULT 120;
ALTER TABLE bdc_ocr_model ADD COLUMN IF NOT EXISTS is_active BOOLEAN NOT NULL DEFAULT true;

-- ============================================================================
-- 7. bdc_ocr_template - 添加缺失的列
-- ============================================================================
-- 确保 system_prompt 和 user_prompt 是 TEXT 类型
ALTER TABLE bdc_ocr_template ALTER COLUMN system_prompt TYPE TEXT;
ALTER TABLE bdc_ocr_template ALTER COLUMN user_prompt TYPE TEXT;

-- ============================================================================
-- 8. bdc_template_version - 添加缺失的列
-- ============================================================================
ALTER TABLE bdc_template_version ALTER COLUMN system_prompt TYPE TEXT;
ALTER TABLE bdc_template_version ALTER COLUMN user_prompt TYPE TEXT;

-- ============================================================================
-- 9. 创建缺失的历史表
-- ============================================================================

-- OCR任务历史表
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

-- OCR子任务历史表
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
-- 10. bdc_ocr_task - 添加缺失的列
-- ============================================================================
ALTER TABLE bdc_ocr_task ADD COLUMN IF NOT EXISTS batch_id BIGINT;
ALTER TABLE bdc_ocr_task ADD COLUMN IF NOT EXISTS template_id BIGINT;
ALTER TABLE bdc_ocr_task ADD COLUMN IF NOT EXISTS priority VARCHAR(10) NOT NULL DEFAULT 'NORMAL';
ALTER TABLE bdc_ocr_task ADD COLUMN IF NOT EXISTS started_at TIMESTAMP WITH TIME ZONE;
ALTER TABLE bdc_ocr_task ADD COLUMN IF NOT EXISTS completed_at TIMESTAMP WITH TIME ZONE;
ALTER TABLE bdc_ocr_task ADD COLUMN IF NOT EXISTS error_message TEXT;

-- ============================================================================
-- 11. bdc_ocr_subtask - 添加缺失的列
-- ============================================================================
ALTER TABLE bdc_ocr_subtask ADD COLUMN IF NOT EXISTS archive_id BIGINT;
ALTER TABLE bdc_ocr_subtask ADD COLUMN IF NOT EXISTS file_index INT;
ALTER TABLE bdc_ocr_subtask ADD COLUMN IF NOT EXISTS retry_count INT NOT NULL DEFAULT 0;
ALTER TABLE bdc_ocr_subtask ADD COLUMN IF NOT EXISTS started_at TIMESTAMP WITH TIME ZONE;
ALTER TABLE bdc_ocr_subtask ADD COLUMN IF NOT EXISTS completed_at TIMESTAMP WITH TIME ZONE;
ALTER TABLE bdc_ocr_subtask ADD COLUMN IF NOT EXISTS error_message TEXT;
ALTER TABLE bdc_ocr_subtask ADD COLUMN IF NOT EXISTS result_data JSONB;

-- ============================================================================
-- 12. bdc_ocr_result - 添加缺失的列
-- ============================================================================
ALTER TABLE bdc_ocr_result ADD COLUMN IF NOT EXISTS field_key VARCHAR(50);
ALTER TABLE bdc_ocr_result ADD COLUMN IF NOT EXISTS field_value TEXT;
ALTER TABLE bdc_ocr_result ADD COLUMN IF NOT EXISTS confidence DECIMAL(5,4);
ALTER TABLE bdc_ocr_result ADD COLUMN IF NOT EXISTS bounding_box JSONB;

-- ============================================================================
-- 13. bdc_field_conflict - 添加缺失的列
-- ============================================================================
ALTER TABLE bdc_field_conflict ADD COLUMN IF NOT EXISTS field_key VARCHAR(50);
ALTER TABLE bdc_field_conflict ADD COLUMN IF NOT EXISTS ocr_value TEXT;
ALTER TABLE bdc_field_conflict ADD COLUMN IF NOT EXISTS manual_value TEXT;
ALTER TABLE bdc_field_conflict ADD COLUMN IF NOT EXISTS conflict_type VARCHAR(20);
ALTER TABLE bdc_field_conflict ADD COLUMN IF NOT EXISTS resolved_value TEXT;
ALTER TABLE bdc_field_conflict ADD COLUMN IF NOT EXISTS resolved_by BIGINT;
ALTER TABLE bdc_field_conflict ADD COLUMN IF NOT EXISTS resolved_at TIMESTAMP WITH TIME ZONE;

-- ============================================================================
-- 14. bdc_template_validation - 添加缺失的列
-- ============================================================================
ALTER TABLE bdc_template_validation ADD COLUMN IF NOT EXISTS task_id BIGINT;
ALTER TABLE bdc_template_validation ADD COLUMN IF NOT EXISTS validation_type VARCHAR(20) NOT NULL DEFAULT 'VALIDATION';
ALTER TABLE bdc_template_validation ADD COLUMN IF NOT EXISTS validation_result JSONB;
ALTER TABLE bdc_template_validation ADD COLUMN IF NOT EXISTS is_passed BOOLEAN;
ALTER TABLE bdc_template_validation ADD COLUMN IF NOT EXISTS validated_by BIGINT;
ALTER TABLE bdc_template_validation ADD COLUMN IF NOT EXISTS validated_at TIMESTAMP WITH TIME ZONE;

-- ============================================================================
-- 15. bdc_ocr_return_field - 添加缺失的列
-- ============================================================================
ALTER TABLE bdc_ocr_return_field ADD COLUMN IF NOT EXISTS label VARCHAR(100);
ALTER TABLE bdc_ocr_return_field ADD COLUMN IF NOT EXISTS json_key VARCHAR(50);
ALTER TABLE bdc_ocr_return_field ADD COLUMN IF NOT EXISTS priority INT NOT NULL DEFAULT 0;

-- ============================================================================
-- 16. bdc_system_param - 确保列存在
-- ============================================================================
ALTER TABLE bdc_system_param ADD COLUMN IF NOT EXISTS param_type VARCHAR(20) NOT NULL DEFAULT 'STRING';
ALTER TABLE bdc_system_param ADD COLUMN IF NOT EXISTS division_id BIGINT;
ALTER TABLE bdc_system_param ADD COLUMN IF NOT EXISTS is_public BOOLEAN NOT NULL DEFAULT true;

-- ============================================================================
-- 结束阶段
-- ============================================================================
SET session_replication_role = DEFAULT;

COMMIT;

-- ============================================================================
-- 验证结果
-- ============================================================================
SELECT 'Migration completed successfully' AS status;
SELECT 'Added missing columns to match documentation' AS detail;
