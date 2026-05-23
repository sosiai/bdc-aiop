"""add legacy OCR compatibility fields

Revision ID: 012_add_legacy_ocr_compat_fields
Revises: 011_add_field_type_class_and_is_select
Create Date: 2026-05-21
"""

from typing import Sequence, Union

from alembic import op


revision: str = "012_add_legacy_ocr_compat_fields"
down_revision: Union[str, None] = "011_add_field_type_class_and_is_select"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # bdc_ocr_task intentionally unchanged. Legacy task-detail context belongs
    # on subtasks, raw results, parsed fields, and union rows.
    op.execute("""
        ALTER TABLE bdc_ocr_subtask
            ADD COLUMN IF NOT EXISTS legacy_task_status INTEGER,
            ADD COLUMN IF NOT EXISTS file_id BIGINT,
            ADD COLUMN IF NOT EXISTS file_pageno INTEGER NOT NULL DEFAULT 1,
            ADD COLUMN IF NOT EXISTS file_name VARCHAR(500),
            ADD COLUMN IF NOT EXISTS file_type INTEGER,
            ADD COLUMN IF NOT EXISTS file_pagecount INTEGER,
            ADD COLUMN IF NOT EXISTS ocr_image_type VARCHAR(100),
            ADD COLUMN IF NOT EXISTS cred_id INTEGER,
            ADD COLUMN IF NOT EXISTS cred_name VARCHAR(200),
            ADD COLUMN IF NOT EXISTS datasource VARCHAR(50),
            ADD COLUMN IF NOT EXISTS main_type_name VARCHAR(500),
            ADD COLUMN IF NOT EXISTS subtype_id INTEGER,
            ADD COLUMN IF NOT EXISTS subtype_name VARCHAR(200),
            ADD COLUMN IF NOT EXISTS is_valid BOOLEAN NOT NULL DEFAULT TRUE,
            ADD COLUMN IF NOT EXISTS dyid VARCHAR(100),
            ADD COLUMN IF NOT EXISTS imgno VARCHAR(200),
            ADD COLUMN IF NOT EXISTS img_uuids TEXT,
            ADD COLUMN IF NOT EXISTS batch_no VARCHAR(100),
            ADD COLUMN IF NOT EXISTS img_batch INTEGER NOT NULL DEFAULT 1
    """)
    op.execute("""
        ALTER TABLE bdc_ocr_result
            ADD COLUMN IF NOT EXISTS bizid VARCHAR(100),
            ADD COLUMN IF NOT EXISTS dyid VARCHAR(100),
            ADD COLUMN IF NOT EXISTS img_type VARCHAR(50),
            ADD COLUMN IF NOT EXISTS imgno VARCHAR(100),
            ADD COLUMN IF NOT EXISTS datasource VARCHAR(50),
            ADD COLUMN IF NOT EXISTS img_urls TEXT,
            ADD COLUMN IF NOT EXISTS img_urls_n TEXT,
            ADD COLUMN IF NOT EXISTS batch_no VARCHAR(100),
            ADD COLUMN IF NOT EXISTS is_processed INTEGER NOT NULL DEFAULT 0,
            ADD COLUMN IF NOT EXISTS img_ids TEXT,
            ADD COLUMN IF NOT EXISTS img_uuids TEXT,
            ADD COLUMN IF NOT EXISTS img_batch INTEGER NOT NULL DEFAULT 1
    """)
    op.execute("""
        ALTER TABLE bdc_ocr_result_fields
            ADD COLUMN IF NOT EXISTS business_id VARCHAR(100),
            ADD COLUMN IF NOT EXISTS bizid VARCHAR(100),
            ADD COLUMN IF NOT EXISTS img_type VARCHAR(50),
            ADD COLUMN IF NOT EXISTS img_type_name VARCHAR(100),
            ADD COLUMN IF NOT EXISTS imgno VARCHAR(100),
            ADD COLUMN IF NOT EXISTS dyid VARCHAR(100),
            ADD COLUMN IF NOT EXISTS img_batch INTEGER NOT NULL DEFAULT 1,
            ADD COLUMN IF NOT EXISTS img_order INTEGER NOT NULL DEFAULT 1,
            ADD COLUMN IF NOT EXISTS img_uuids TEXT,
            ADD COLUMN IF NOT EXISTS img_file_name VARCHAR(1000),
            ADD COLUMN IF NOT EXISTS img_width INTEGER NOT NULL DEFAULT 0,
            ADD COLUMN IF NOT EXISTS img_height INTEGER NOT NULL DEFAULT 0,
            ADD COLUMN IF NOT EXISTS bbox_x1 INTEGER NOT NULL DEFAULT 0,
            ADD COLUMN IF NOT EXISTS bbox_y1 INTEGER NOT NULL DEFAULT 0,
            ADD COLUMN IF NOT EXISTS bbox_x2 INTEGER NOT NULL DEFAULT 0,
            ADD COLUMN IF NOT EXISTS bbox_y2 INTEGER NOT NULL DEFAULT 0,
            ADD COLUMN IF NOT EXISTS page INTEGER NOT NULL DEFAULT 1,
            ADD COLUMN IF NOT EXISTS field_type_name VARCHAR(50),
            ADD COLUMN IF NOT EXISTS ori_field_value TEXT,
            ADD COLUMN IF NOT EXISTS check_status INTEGER NOT NULL DEFAULT 0,
            ADD COLUMN IF NOT EXISTS check_remark TEXT,
            ADD COLUMN IF NOT EXISTS sync_status INTEGER NOT NULL DEFAULT 0,
            ADD COLUMN IF NOT EXISTS is_processed INTEGER NOT NULL DEFAULT 0,
            ADD COLUMN IF NOT EXISTS is_same INTEGER NOT NULL DEFAULT 0,
            ADD COLUMN IF NOT EXISTS datasource VARCHAR(50),
            ADD COLUMN IF NOT EXISTS batch_no VARCHAR(100)
    """)
    op.execute("""
        ALTER TABLE bdc_ocr_result_union
            ADD COLUMN IF NOT EXISTS ori_field_value TEXT,
            ADD COLUMN IF NOT EXISTS is_same INTEGER NOT NULL DEFAULT 0,
            ADD COLUMN IF NOT EXISTS sync_status INTEGER NOT NULL DEFAULT 0,
            ADD COLUMN IF NOT EXISTS sync_fail_reason TEXT,
            ADD COLUMN IF NOT EXISTS selected_field_id INTEGER,
            ADD COLUMN IF NOT EXISTS img_type VARCHAR(50),
            ADD COLUMN IF NOT EXISTS imgno VARCHAR(100),
            ADD COLUMN IF NOT EXISTS dyid VARCHAR(100)
    """)

    indexes = [
        "CREATE INDEX IF NOT EXISTS ix_bdc_ocr_subtask_legacy_task_status ON bdc_ocr_subtask (legacy_task_status)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_ocr_subtask_imgno_ocr_image_type ON bdc_ocr_subtask (imgno, ocr_image_type)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_ocr_subtask_datasource_division_batch ON bdc_ocr_subtask (datasource, division_id, batch_no)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_ocr_result_is_processed ON bdc_ocr_result (is_processed)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_ocr_result_datasource_division_batch ON bdc_ocr_result (datasource, division_id, batch_no)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_ocr_result_bizid ON bdc_ocr_result (bizid)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_ocr_result_imgno ON bdc_ocr_result (imgno)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_ocr_result_img_type ON bdc_ocr_result (img_type)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_ocr_result_fields_business_id ON bdc_ocr_result_fields (business_id)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_ocr_result_fields_bizid ON bdc_ocr_result_fields (bizid)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_ocr_result_fields_biz_img_division ON bdc_ocr_result_fields (bizid, img_type, imgno, division_id)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_ocr_result_fields_processed_same_select ON bdc_ocr_result_fields (is_processed, is_same, is_select)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_ocr_result_fields_sync_status ON bdc_ocr_result_fields (sync_status)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_ocr_result_fields_img_type_class ON bdc_ocr_result_fields (img_type, field_type_class)",
    ]
    for statement in indexes:
        op.execute(statement)


def downgrade() -> None:
    # Keep downgrade non-destructive because these compatibility columns may
    # already exist in partially upgraded databases.
    pass
