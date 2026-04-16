"""add_template_history_table

Revision ID: 006_add_template_history_table
Revises: 005_add_prompt_template_table
Create Date: 2026-04-16

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '006_add_template_history_table'
down_revision: Union[str, None] = '005_add_prompt_template_table'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 创建模板历史记录表
    op.create_table(
        'bdc_template_history',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('template_id', sa.Integer(), nullable=False),
        sa.Column('action', sa.String(length=20), nullable=False),
        sa.Column('operator_id', sa.Integer(), nullable=True),
        sa.Column('detail', sa.String(length=1000), nullable=True),
        sa.Column('version', sa.String(length=20), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
    )

    # 添加主键
    op.execute("ALTER TABLE bdc_template_history ADD CONSTRAINT bdc_template_history_pkey PRIMARY KEY (id)")

    # 添加外键
    op.create_foreign_key(
        'bdc_template_history_template_fkey',
        'bdc_template_history', 'bdc_ocr_template',
        ['template_id'], ['id']
    )

    # 添加索引
    op.create_index('ix_bdc_template_history_template_id', 'bdc_template_history', ['template_id'], unique=False)
    op.create_index('ix_bdc_template_history_action', 'bdc_template_history', ['action'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_bdc_template_history_action', table_name='bdc_template_history')
    op.drop_index('ix_bdc_template_history_template_id', table_name='bdc_template_history')
    op.drop_constraint('bdc_template_history_template_fkey', table_name='bdc_template_history')
    op.drop_table('bdc_template_history')
