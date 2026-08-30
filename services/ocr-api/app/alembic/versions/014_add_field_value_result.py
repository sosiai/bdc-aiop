"""add field_value_result column for standardized field values (from bdc_ocr_v1.7)

Revision ID: 014_add_field_value_result
Revises: 013_add_ocr_lookup_rules
Create Date: 2026-06-23
"""

from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "014_add_field_value_result"
down_revision: Union[str, None] = "013_add_ocr_lookup_rules"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        ALTER TABLE bdc_ocr_result_fields
            ADD COLUMN IF NOT EXISTS field_value_result TEXT
    """)


def downgrade() -> None:
    op.execute("""
        ALTER TABLE bdc_ocr_result_fields
            DROP COLUMN IF EXISTS field_value_result
    """)
