"""add archive_type_name to archive tables

Revision ID: 003_add_archive_type_name
Revises: 002_add_soft_delete_columns
Create Date: 2026-05-12

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '003_add_archive_type_name'
down_revision: Union[str, None] = '002_add_soft_delete_columns'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add archive_type_name to bdc_archive_batch
    op.add_column(
        'bdc_archive_batch',
        sa.Column('archive_type_name', sa.String(length=100), nullable=True)
    )
    # Add archive_type_name to bdc_archive
    op.add_column(
        'bdc_archive',
        sa.Column('archive_type_name', sa.String(length=100), nullable=True)
    )


def downgrade() -> None:
    op.drop_column('bdc_archive', 'archive_type_name')
    op.drop_column('bdc_archive_batch', 'archive_type_name')