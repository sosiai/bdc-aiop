"""add review fields to ocr results

Revision ID: 010_add_review_fields_to_ocr_results
Revises: 009_remove_source_field_id_from_result_fields
Create Date: 2026-05-08
"""

from typing import Sequence, Union

from alembic import op


revision: str = "010_add_review_fields_to_ocr_results"
down_revision: Union[str, None] = "009_remove_source_field_id_from_result_fields"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    result_field_columns = (
        "field_path VARCHAR(255)",
        "source_name VARCHAR(100)",
        "field_order INTEGER NOT NULL DEFAULT 0",
        "field_type VARCHAR(20) NOT NULL DEFAULT 'scalar'",
        "review_status VARCHAR(20) NOT NULL DEFAULT 'pending'",
        "review_result VARCHAR(20)",
        "issue_category VARCHAR(50)",
        "issue_subcategory VARCHAR(100)",
        "review_note TEXT",
        "reviewed_by INTEGER",
        "reviewed_at TIMESTAMP",
    )
    for column in result_field_columns:
        op.execute(
            f"ALTER TABLE bdc_ocr_result_fields ADD COLUMN IF NOT EXISTS {column}"
        )

    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_bdc_ocr_result_fields_review_status "
        "ON bdc_ocr_result_fields (review_status)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_bdc_ocr_result_fields_issue_category "
        "ON bdc_ocr_result_fields (issue_category)"
    )

    result_union_columns = (
        "review_status VARCHAR(20) NOT NULL DEFAULT 'pending'",
        "review_result VARCHAR(20)",
        "issue_category VARCHAR(50)",
        "issue_subcategory VARCHAR(100)",
        "review_note TEXT",
        "reviewed_by INTEGER",
        "reviewed_at TIMESTAMP",
    )
    for column in result_union_columns:
        op.execute(
            f"ALTER TABLE bdc_ocr_result_union ADD COLUMN IF NOT EXISTS {column}"
        )

    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_bdc_ocr_result_union_review_status "
        "ON bdc_ocr_result_union (review_status)"
    )


def downgrade() -> None:
    pass
