"""add task concurrency column

Revision ID: 20260406
Revises: 20260405_rbac_menu
Create Date: 2026-04-06

"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '20260406'
down_revision = '20260405_rbac_menu'
branch_labels = None
depends_on = None


def upgrade():
    # 为 bdc_ocr_task 表添加 concurrency 列
    op.add_column(
        'bdc_ocr_task',
        sa.Column('concurrency', sa.Integer(), nullable=False, server_default='5')
    )


def downgrade():
    op.drop_column('bdc_ocr_task', 'concurrency')
