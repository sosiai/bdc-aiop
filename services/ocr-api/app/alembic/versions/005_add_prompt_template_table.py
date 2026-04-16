"""add_prompt_template_table

Revision ID: 005_add_prompt_template_table
Revises: 004_add_archive_id_to_template
Create Date: 2026-04-16

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '005_add_prompt_template_table'
down_revision: Union[str, None] = '004_add_archive_id_to_template'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 创建提示词模板表
    op.create_table(
        'bdc_prompt_template',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.String(length=500), nullable=True),
        sa.Column('system_prompt', sa.Text(), nullable=False),
        sa.Column('user_prompt', sa.Text(), nullable=True),
        sa.Column('category', sa.String(length=20), nullable=False, server_default='user'),
        sa.Column('is_default', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('division_id', sa.Integer(), nullable=True),
        sa.Column('created_by', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
    )

    # 添加主键
    op.execute("ALTER TABLE bdc_prompt_template ADD CONSTRAINT bdc_prompt_template_pkey PRIMARY KEY (id)")

    # 添加索引
    op.create_index('ix_bdc_prompt_template_division_id', 'bdc_prompt_template', ['division_id'], unique=False)
    op.create_index('ix_bdc_prompt_template_category', 'bdc_prompt_template', ['category'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_bdc_prompt_template_category', table_name='bdc_prompt_template')
    op.drop_index('ix_bdc_prompt_template_division_id', table_name='bdc_prompt_template')
    op.drop_table('bdc_prompt_template')
