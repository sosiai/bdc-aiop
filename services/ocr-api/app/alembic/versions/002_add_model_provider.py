"""add model provider

Revision ID: 002_add_model_provider
Revises: 001_initial_ocr_tables
Create Date: 2026-03-26

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '002_add_model_provider'
down_revision: Union[str, None] = '001_initial_ocr_tables'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add model_provider column to bdc_ocr_template
    op.add_column(
        'bdc_ocr_template',
        sa.Column('model_provider', sa.String(length=20), nullable=False, server_default='ollama')
    )


def downgrade() -> None:
    op.drop_column('bdc_ocr_template', 'model_provider')
