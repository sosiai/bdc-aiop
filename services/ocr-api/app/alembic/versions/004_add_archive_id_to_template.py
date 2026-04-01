"""add archive_id to ocr_template

Revision ID: 004_add_archive_id_to_template
Revises: 003_add_division_id
Create Date: 2026-04-01

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '004_add_archive_id_to_template'
down_revision: Union[str, None] = '003_add_division_id'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 添加 archive_id 字段到 ocr_template 表
    op.add_column('bdc_ocr_template', sa.Column('archive_id', sa.Integer(), nullable=True))
    # 添加备注说明此字段用于关联上传的档案
    op.create_index('ix_bdc_ocr_template_archive_id', 'bdc_ocr_template', ['archive_id'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_bdc_ocr_template_archive_id', table_name='bdc_ocr_template')
    op.drop_column('bdc_ocr_template', 'archive_id')
