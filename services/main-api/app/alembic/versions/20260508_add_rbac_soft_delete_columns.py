"""add rbac soft delete columns

Revision ID: 20260508_add_rbac_soft_delete_columns
Revises: 20260508_add_alert_rule_soft_delete_columns
Create Date: 2026-05-08
"""
from typing import Sequence, Union

from alembic import op


revision: str = "20260508_add_rbac_soft_delete_columns"
down_revision: Union[str, None] = "20260508_add_alert_record_updated_at"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


TABLES = (
    "bdc_division",
    "bdc_role",
    "bdc_permission",
    "bdc_user_group",
)


def upgrade() -> None:
    for table in TABLES:
        op.execute(
            f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN NOT NULL DEFAULT FALSE"
        )
        op.execute(f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP")
        op.execute(
            f"CREATE INDEX IF NOT EXISTS ix_{table}_is_deleted ON {table} (is_deleted)"
        )


def downgrade() -> None:
    pass
