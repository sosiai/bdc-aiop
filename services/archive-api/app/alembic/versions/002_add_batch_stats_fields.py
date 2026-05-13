"""add_batch_stats_fields

Revision ID: 002_add_batch_stats_fields
Revises: 001_initial_archive_tables
Create Date: 2026-05-13

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '002_add_batch_stats_fields'
down_revision: Union[str, None] = '001_initial_archive_tables'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 添加批次统计字段
    op.add_column('bdc_archive_batch',
        sa.Column('processed_count', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('bdc_archive_batch',
        sa.Column('success_count', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('bdc_archive_batch',
        sa.Column('failed_count', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('bdc_archive_batch',
        sa.Column('no_file_count', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('bdc_archive_batch',
        sa.Column('last_progress_at', sa.DateTime(), nullable=True))

    # 为 bdc_archive_file 添加复合索引加速统计查询
    op.create_index('idx_archive_file_batch_preprocess', 'bdc_archive_file',
        ['archive_id', 'is_preprocessed', 'is_deleted'])


def downgrade() -> None:
    op.drop_index('idx_archive_file_batch_preprocess', table_name='bdc_archive_file')
    op.drop_column('bdc_archive_batch', 'last_progress_at')
    op.drop_column('bdc_archive_batch', 'no_file_count')
    op.drop_column('bdc_archive_batch', 'failed_count')
    op.drop_column('bdc_archive_batch', 'success_count')
    op.drop_column('bdc_archive_batch', 'processed_count')