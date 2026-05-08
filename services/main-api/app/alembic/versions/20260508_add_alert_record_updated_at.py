"""add alert record updated_at column

Revision ID: 20260508_add_alert_record_updated_at
Revises: 20260508_add_alert_rule_soft_delete_columns
Create Date: 2026-05-08
"""
from typing import Sequence, Union

from alembic import op


revision: str = "20260508_add_alert_record_updated_at"
down_revision: Union[str, None] = "20260508_add_alert_rule_soft_delete_columns"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE bdc_alert_record ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP")
    op.execute(
        "UPDATE bdc_alert_record "
        "SET updated_at = COALESCE(updated_at, created_at, now()) "
        "WHERE updated_at IS NULL"
    )


def downgrade() -> None:
    pass
