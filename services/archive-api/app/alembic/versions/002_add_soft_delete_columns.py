"""add soft delete columns to archive tables

Revision ID: 002_add_soft_delete_columns
Revises: 001_initial_archive_tables
Create Date: 2026-05-08

"""
from typing import Sequence, Union

from alembic import op


revision: str = "002_add_soft_delete_columns"
down_revision: Union[str, None] = "001_initial_archive_tables"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


TABLES = (
    "bdc_archive_batch",
    "bdc_archive",
    "bdc_archive_file",
    "bdc_business_source",
    "bdc_verification_task",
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
    # Database deletion/drop operations are intentionally disabled by project policy.
    pass
