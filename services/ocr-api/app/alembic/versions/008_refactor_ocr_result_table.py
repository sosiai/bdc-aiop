"""refactor_ocr_result_table

将 bdc_ocr_result 从旧的扁平时式重构为包含业务上下文、OCR原始结果、解析状态、审核状态和同步状态的复合结构。

Revision ID: 008_refactor_ocr_result_table
Revises: 007_add_ocr_result_fields_and_union_tables
Create Date: 2026-04-21

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '008_refactor_ocr_result_table'
down_revision: Union[str, None] = '007_add_ocr_result_fields_and_union_tables'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. 添加业务上下文字段
    op.add_column(
        'bdc_ocr_result',
        sa.Column('business_id', sa.String(length=100), nullable=False, server_default='')
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('business_type', sa.String(length=50), nullable=False, server_default='')
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('division_id', sa.Integer(), nullable=False, server_default='0')
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('archive_id', sa.Integer(), nullable=True)
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('archive_type', sa.String(length=50), nullable=False, server_default='')
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('archive_file_uuids', postgresql.JSON(astext_type=sa.Text()), nullable=True)
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('archive_code', sa.String(length=100), nullable=True)
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('ocr_template_id', sa.Integer(), nullable=True)
    )

    # 2. 添加 OCR 原始结果字段（替代旧的 field_name/field_value 等）
    op.add_column(
        'bdc_ocr_result',
        sa.Column('ocr_result_json', postgresql.JSON(astext_type=sa.Text()), nullable=False, server_default='{}')
    )

    # 3. 添加解析状态字段
    op.add_column(
        'bdc_ocr_result',
        sa.Column('parse_status', sa.String(length=20), nullable=False, server_default='pending')
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('parse_error', sa.Text(), nullable=True)
    )

    # 4. 添加整体审核状态字段
    op.add_column(
        'bdc_ocr_result',
        sa.Column('audit_status', sa.String(length=20), nullable=False, server_default='pending')
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('audit_type', sa.String(length=20), nullable=False, server_default='auto')
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('audit_rule', sa.String(length=100), nullable=True)
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('audited_by', sa.Integer(), nullable=True)
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('audited_at', sa.DateTime(), nullable=True)
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('audit_comment', sa.Text(), nullable=True)
    )

    # 5. 添加同步状态字段
    op.add_column(
        'bdc_ocr_result',
        sa.Column('is_synced', sa.Boolean(), nullable=False, server_default='false')
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('synced_at', sa.DateTime(), nullable=True)
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('sync_fail_reason', sa.Text(), nullable=True)
    )

    # 6. 删除旧的扁平时式字段
    op.drop_column('bdc_ocr_result', 'field_name')
    op.drop_column('bdc_ocr_result', 'field_value')
    op.drop_column('bdc_ocr_result', 'confidence')
    op.drop_column('bdc_ocr_result', 'source_field_id')

    # 7. 为 business_id 和 ocr_result_json 创建索引（可选，用于查询优化）
    op.create_index('ix_bdc_ocr_result_business_id', 'bdc_ocr_result', ['business_id'], unique=False)
    op.create_index('ix_bdc_ocr_result_parse_status', 'bdc_ocr_result', ['parse_status'], unique=False)
    op.create_index('ix_bdc_ocr_result_audit_status', 'bdc_ocr_result', ['audit_status'], unique=False)


def downgrade() -> None:
    # 回滚：删除新字段，恢复旧字段
    op.drop_index('ix_bdc_ocr_result_audit_status', table_name='bdc_ocr_result')
    op.drop_index('ix_bdc_ocr_result_parse_status', table_name='bdc_ocr_result')
    op.drop_index('ix_bdc_ocr_result_business_id', table_name='bdc_ocr_result')

    # 恢复旧的扁平时式字段
    op.add_column(
        'bdc_ocr_result',
        sa.Column('source_field_id', sa.String(length=100), nullable=True)
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('confidence', sa.Float(), nullable=True)
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('field_value', sa.Text(), nullable=True)
    )
    op.add_column(
        'bdc_ocr_result',
        sa.Column('field_name', sa.String(length=100), nullable=False)
    )

    # 删除同步状态字段
    op.drop_column('bdc_ocr_result', 'sync_fail_reason')
    op.drop_column('bdc_ocr_result', 'synced_at')
    op.drop_column('bdc_ocr_result', 'is_synced')

    # 删除审核状态字段
    op.drop_column('bdc_ocr_result', 'audit_comment')
    op.drop_column('bdc_ocr_result', 'audited_at')
    op.drop_column('bdc_ocr_result', 'audited_by')
    op.drop_column('bdc_ocr_result', 'audit_rule')
    op.drop_column('bdc_ocr_result', 'audit_type')
    op.drop_column('bdc_ocr_result', 'audit_status')

    # 删除解析状态字段
    op.drop_column('bdc_ocr_result', 'parse_error')
    op.drop_column('bdc_ocr_result', 'parse_status')

    # 删除 OCR 原始结果字段
    op.drop_column('bdc_ocr_result', 'ocr_result_json')

    # 删除业务上下文字段
    op.drop_column('bdc_ocr_result', 'ocr_template_id')
    op.drop_column('bdc_ocr_result', 'archive_code')
    op.drop_column('bdc_ocr_result', 'archive_file_uuids')
    op.drop_column('bdc_ocr_result', 'archive_type')
    op.drop_column('bdc_ocr_result', 'archive_id')
    op.drop_column('bdc_ocr_result', 'division_id')
    op.drop_column('bdc_ocr_result', 'business_type')
    op.drop_column('bdc_ocr_result', 'business_id')
