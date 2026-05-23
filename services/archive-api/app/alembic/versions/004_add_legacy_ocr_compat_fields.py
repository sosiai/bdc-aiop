"""add legacy OCR compatibility fields to archive tables

Revision ID: 004_add_legacy_ocr_compat_fields
Revises: 002_add_batch_stats_fields, 003_add_archive_type_name
Create Date: 2026-05-21
"""

from typing import Sequence, Union

from alembic import op


revision: str = "004_add_legacy_ocr_compat_fields"
down_revision: Union[str, tuple[str, str], None] = (
    "002_add_batch_stats_fields",
    "003_add_archive_type_name",
)
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        ALTER TABLE bdc_business_source
            ADD COLUMN IF NOT EXISTS batch_no VARCHAR(100),
            ADD COLUMN IF NOT EXISTS bizno VARCHAR(100),
            ADD COLUMN IF NOT EXISTS main_type_name VARCHAR(200),
            ADD COLUMN IF NOT EXISTS is_finish BOOLEAN NOT NULL DEFAULT FALSE,
            ADD COLUMN IF NOT EXISTS legacy_source_id VARCHAR(100)
    """)
    op.execute("""
        ALTER TABLE bdc_archive_file
            ADD COLUMN IF NOT EXISTS instid BIGINT,
            ADD COLUMN IF NOT EXISTS itemid BIGINT,
            ADD COLUMN IF NOT EXISTS itemname VARCHAR(200),
            ADD COLUMN IF NOT EXISTS showname VARCHAR(500),
            ADD COLUMN IF NOT EXISTS pageno INTEGER NOT NULL DEFAULT 1,
            ADD COLUMN IF NOT EXISTS imgno VARCHAR(100),
            ADD COLUMN IF NOT EXISTS cred_id INTEGER,
            ADD COLUMN IF NOT EXISTS cred_name VARCHAR(200),
            ADD COLUMN IF NOT EXISTS ocr_img_type VARCHAR(50),
            ADD COLUMN IF NOT EXISTS dyid VARCHAR(100),
            ADD COLUMN IF NOT EXISTS img_urls TEXT,
            ADD COLUMN IF NOT EXISTS ocr_type INTEGER,
            ADD COLUMN IF NOT EXISTS has_task BOOLEAN NOT NULL DEFAULT FALSE,
            ADD COLUMN IF NOT EXISTS img_width INTEGER,
            ADD COLUMN IF NOT EXISTS img_height INTEGER,
            ADD COLUMN IF NOT EXISTS batch_no VARCHAR(100)
    """)

    indexes = [
        "CREATE INDEX IF NOT EXISTS ix_bdc_business_source_batch_business_division_dyid ON bdc_business_source (batch_id, business_id, division_id, dyid)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_business_source_batch_no ON bdc_business_source (batch_no)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_business_source_datasource ON bdc_business_source (datasource)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_business_source_division_id ON bdc_business_source (division_id)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_archive_file_imgno ON bdc_archive_file (imgno)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_archive_file_ocr_img_type ON bdc_archive_file (ocr_img_type)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_archive_file_batch_no ON bdc_archive_file (batch_no)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_archive_file_division_id ON bdc_archive_file (division_id)",
        "CREATE INDEX IF NOT EXISTS ix_bdc_archive_file_has_task ON bdc_archive_file (has_task)",
    ]
    for statement in indexes:
        op.execute(statement)


def downgrade() -> None:
    # Keep downgrade non-destructive because these compatibility columns may
    # already exist in partially upgraded databases.
    pass
