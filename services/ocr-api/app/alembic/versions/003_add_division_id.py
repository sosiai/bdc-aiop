"""add division_id fields

Revision ID: 003_add_division_id
Revises: 002_add_model_provider
Create Date: 2026-03-31

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '003_add_division_id'
down_revision: Union[str, None] = '002_add_model_provider'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. bdc_ocr_template 表添加 division_id
    op.add_column(
        'bdc_ocr_template',
        sa.Column('division_id', sa.Integer(), nullable=True, index=True)
    )

    # 2. bdc_ocr_task 表添加 division_id
    op.add_column(
        'bdc_ocr_task',
        sa.Column('division_id', sa.Integer(), nullable=True, index=True)
    )

    # 3. bdc_template_validation 表添加 division_id
    op.add_column(
        'bdc_template_validation',
        sa.Column('division_id', sa.Integer(), nullable=True, index=True)
    )


def downgrade() -> None:
    op.drop_column('bdc_template_validation', 'division_id')
    op.drop_column('bdc_ocr_task', 'division_id')
    op.drop_column('bdc_ocr_template', 'division_id')
