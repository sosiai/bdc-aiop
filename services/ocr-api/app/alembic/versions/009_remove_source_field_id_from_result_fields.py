"""remove_source_field_id_from_result_fields

删除 bdc_ocr_result_fields.source_field_id 冗余字段。

Revision ID: 009_remove_source_field_id_from_result_fields
Revises: 008_refactor_ocr_result_table
Create Date: 2026-04-22

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '009_remove_source_field_id_from_result_fields'
down_revision: Union[str, None] = '008_refactor_ocr_result_table'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_column('bdc_ocr_result_fields', 'source_field_id')


def downgrade() -> None:
    op.add_column(
        'bdc_ocr_result_fields',
        sa.Column('source_field_id', sa.String(length=100), nullable=True)
    )
