ALTER TABLE bdc_ocr_result
    ADD COLUMN IF NOT EXISTS lookup_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    ADD COLUMN IF NOT EXISTS lookup_error TEXT,
    ADD COLUMN IF NOT EXISTS lookup_started_at TIMESTAMP,
    ADD COLUMN IF NOT EXISTS lookup_completed_at TIMESTAMP;

CREATE TABLE IF NOT EXISTS bdc_ocr_lookup_rule (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    field_scope VARCHAR(20) NOT NULL,
    field_key VARCHAR(100),
    business_field_id VARCHAR(100),
    archive_type VARCHAR(50),
    division_id INTEGER,
    data_source_id BIGINT NOT NULL REFERENCES bdc_data_source(id),
    lookup_table VARCHAR(255) NOT NULL,
    lookup_field VARCHAR(100) NOT NULL,
    lookup_key_column VARCHAR(100) NOT NULL,
    lookup_key_source VARCHAR(50) NOT NULL,
    key_type VARCHAR(20) NOT NULL DEFAULT 'string',
    compare_type VARCHAR(20) NOT NULL DEFAULT 'exact',
    compare_config JSONB,
    priority INTEGER NOT NULL DEFAULT 1,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS ix_bdc_ocr_result_lookup_status
    ON bdc_ocr_result (lookup_status);

CREATE INDEX IF NOT EXISTS ix_bdc_ocr_lookup_rule_scope_key
    ON bdc_ocr_lookup_rule (field_scope, field_key, business_field_id);

CREATE INDEX IF NOT EXISTS ix_bdc_ocr_lookup_rule_division_archive
    ON bdc_ocr_lookup_rule (division_id, archive_type);

CREATE INDEX IF NOT EXISTS ix_bdc_ocr_lookup_rule_active_priority
    ON bdc_ocr_lookup_rule (is_active, priority);
