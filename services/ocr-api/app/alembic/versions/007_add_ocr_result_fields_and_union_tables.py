"""add_ocr_result_fields_and_union_tables

Revision ID: 007_add_ocr_result_fields_and_union_tables
Revises: 006_add_template_history_table
Create Date: 2026-04-21

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '007_add_ocr_result_fields_and_union_tables'
down_revision: Union[str, None] = '006_add_template_history_table'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 创建 OCR 结果字段表
    op.create_table(
        'bdc_ocr_result_fields',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('ocr_result_id', sa.Integer(), nullable=False),
        sa.Column('field_key', sa.String(length=100), nullable=False),
        sa.Column('field_category', sa.String(length=20), nullable=False, server_default='SCALAR'),
        sa.Column('field_value', sa.Text(), nullable=True),
        sa.Column('field_confidence', sa.Float(), nullable=True),
        sa.Column('field_bbox', sa.JSON(), nullable=True),
        sa.Column('field_page', sa.Integer(), nullable=True),
        sa.Column('parent_key', sa.String(length=100), nullable=True),
        sa.Column('line_index', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('audit_status', sa.String(length=20), nullable=False, server_default='pending'),
        sa.Column('audit_decision', sa.String(length=20), nullable=True),
        sa.Column('field_corrected_value', sa.Text(), nullable=True),
        sa.Column('audited_by', sa.Integer(), nullable=True),
        sa.Column('audited_at', sa.DateTime(), nullable=True),
        sa.Column('audit_comment', sa.Text(), nullable=True),
        sa.Column('source_field_id', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
    )

    # 添加主键
    op.execute("ALTER TABLE bdc_ocr_result_fields ADD CONSTRAINT bdc_ocr_result_fields_pkey PRIMARY KEY (id)")

    # 添加外键
    op.create_foreign_key(
        'bdc_ocr_result_fields_ocr_result_fkey',
        'bdc_ocr_result_fields', 'bdc_ocr_result',
        ['ocr_result_id'], ['id']
    )

    # 添加索引
    op.create_index('ix_bdc_ocr_result_fields_ocr_result_id', 'bdc_ocr_result_fields', ['ocr_result_id'], unique=False)
    op.create_index('ix_bdc_ocr_result_fields_field_key', 'bdc_ocr_result_fields', ['field_key'], unique=False)
    op.create_index('ix_bdc_ocr_result_fields_parent_key', 'bdc_ocr_result_fields', ['parent_key'], unique=False)
    op.create_index('ix_bdc_ocr_result_fields_audit_status', 'bdc_ocr_result_fields', ['audit_status'], unique=False)

    # 创建 OCR 结果合并表
    op.create_table(
        'bdc_ocr_result_union',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('ocr_result_id', sa.Integer(), nullable=False),
        sa.Column('business_id', sa.String(length=100), nullable=False),
        sa.Column('business_type', sa.String(length=50), nullable=True),
        sa.Column('division_id', sa.Integer(), nullable=False),
        sa.Column('archive_id', sa.Integer(), nullable=True),
        sa.Column('archive_type', sa.String(length=50), nullable=True),
        sa.Column('ocr_template_id', sa.Integer(), nullable=True),
        sa.Column('business_field_id', sa.String(length=100), nullable=False),
        sa.Column('business_field_name', sa.String(length=100), nullable=False),
        sa.Column('field_value', sa.Text(), nullable=True),
        sa.Column('field_confidence', sa.Float(), nullable=True),
        sa.Column('source_field_key', sa.String(length=100), nullable=True),
        sa.Column('source_values', sa.JSON(), nullable=True),
        sa.Column('audit_status', sa.String(length=20), nullable=False, server_default='pending'),
        sa.Column('audited_by', sa.Integer(), nullable=True),
        sa.Column('audited_at', sa.DateTime(), nullable=True),
        sa.Column('field_corrected_value', sa.Text(), nullable=True),
        sa.Column('audit_comment', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
    )

    # 添加主键
    op.execute("ALTER TABLE bdc_ocr_result_union ADD CONSTRAINT bdc_ocr_result_union_pkey PRIMARY KEY (id)")

    # 添加外键
    op.create_foreign_key(
        'bdc_ocr_result_union_ocr_result_fkey',
        'bdc_ocr_result_union', 'bdc_ocr_result',
        ['ocr_result_id'], ['id']
    )

    # 添加索引
    op.create_index('ix_bdc_ocr_result_union_ocr_result_id', 'bdc_ocr_result_union', ['ocr_result_id'], unique=False)
    op.create_index('ix_bdc_ocr_result_union_business_id', 'bdc_ocr_result_union', ['business_id'], unique=False)
    op.create_index('ix_bdc_ocr_result_union_business_field_id', 'bdc_ocr_result_union', ['business_field_id'], unique=False)
    op.create_index('ix_bdc_ocr_result_union_audit_status', 'bdc_ocr_result_union', ['audit_status'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_bdc_ocr_result_union_audit_status', table_name='bdc_ocr_result_union')
    op.drop_index('ix_bdc_ocr_result_union_business_field_id', table_name='bdc_ocr_result_union')
    op.drop_index('ix_bdc_ocr_result_union_business_id', table_name='bdc_ocr_result_union')
    op.drop_index('ix_bdc_ocr_result_union_ocr_result_id', table_name='bdc_ocr_result_union')
    op.drop_constraint('bdc_ocr_result_union_ocr_result_fkey', table_name='bdc_ocr_result_union')
    op.drop_table('bdc_ocr_result_union')

    op.drop_index('ix_bdc_ocr_result_fields_audit_status', table_name='bdc_ocr_result_fields')
    op.drop_index('ix_bdc_ocr_result_fields_parent_key', table_name='bdc_ocr_result_fields')
    op.drop_index('ix_bdc_ocr_result_fields_field_key', table_name='bdc_ocr_result_fields')
    op.drop_index('ix_bdc_ocr_result_fields_ocr_result_id', table_name='bdc_ocr_result_fields')
    op.drop_constraint('bdc_ocr_result_fields_ocr_result_fkey', table_name='bdc_ocr_result_fields')
    op.drop_table('bdc_ocr_result_fields')