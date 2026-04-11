"""Add alert rule and alert record tables

Revision ID: 20260408_add_alert_tables
Revises: 20260408_add_user_group_tables
Create Date: 2026-04-08
"""
from typing import Sequence

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '20260408_add_alert_tables'
down_revision: str = '5f8a2b1c4d6e'
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    # Create bdc_alert_rule table
    op.create_table(
        'bdc_alert_rule',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('rule_name', sa.String(length=100), nullable=False),
        sa.Column('alert_type', sa.String(length=50), nullable=False),
        sa.Column('threshold_value', sa.Float(), nullable=False),
        sa.Column('threshold_period_minutes', sa.Integer(), server_default='5', nullable=False),
        sa.Column('enabled', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('division_id', sa.Integer(), nullable=True),
        sa.Column('notify_emails', sa.String(length=500), nullable=True),
        sa.Column('description', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_bdc_alert_rule_division_id', 'bdc_alert_rule', ['division_id'])
    op.create_index('ix_bdc_alert_rule_enabled', 'bdc_alert_rule', ['enabled'])

    # Create bdc_alert_record table
    op.create_table(
        'bdc_alert_record',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('rule_id', sa.Integer(), nullable=True),
        sa.Column('alert_type', sa.String(length=50), nullable=False),
        sa.Column('trigger_value', sa.Float(), nullable=False),
        sa.Column('threshold_value', sa.Float(), nullable=False),
        sa.Column('message', sa.String(length=500), nullable=False),
        sa.Column('is_resolved', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('resolved_by', sa.Integer(), nullable=True),
        sa.Column('resolved_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['rule_id'], ['bdc_alert_rule.id'], ondelete='SET NULL')
    )
    op.create_index('ix_bdc_alert_record_rule_id', 'bdc_alert_record', ['rule_id'])
    op.create_index('ix_bdc_alert_record_is_resolved', 'bdc_alert_record', ['is_resolved'])


def downgrade() -> None:
    op.drop_table('bdc_alert_record')
    op.drop_table('bdc_alert_rule')
