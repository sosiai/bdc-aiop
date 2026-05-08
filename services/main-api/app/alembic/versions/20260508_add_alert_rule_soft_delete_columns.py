"""add alert rule soft delete columns

Revision ID: 20260508_add_alert_rule_soft_delete_columns
Revises: 20260508_add_prompt_template_compat_columns
Create Date: 2026-05-08
"""
from typing import Sequence, Union

from alembic import op


revision: str = "20260508_add_alert_rule_soft_delete_columns"
down_revision: Union[str, None] = "20260508_add_prompt_template_compat_columns"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        "ALTER TABLE bdc_alert_rule "
        "ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN NOT NULL DEFAULT FALSE"
    )
    op.execute("ALTER TABLE bdc_alert_rule ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP")
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_bdc_alert_rule_is_deleted "
        "ON bdc_alert_rule (is_deleted)"
    )


def downgrade() -> None:
    pass
