"""add prompt template compatibility columns

Revision ID: 20260508_add_prompt_template_compat_columns
Revises: 20260508_add_archive_soft_delete_columns
Create Date: 2026-05-08
"""
from typing import Sequence, Union

from alembic import op


revision: str = "20260508_add_prompt_template_compat_columns"
down_revision: Union[str, None] = "20260508_add_archive_soft_delete_columns"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE bdc_prompt_template ADD COLUMN IF NOT EXISTS name VARCHAR(100)")
    op.execute(
        "UPDATE bdc_prompt_template "
        "SET name = COALESCE(name, template_name, '未命名模板') "
        "WHERE name IS NULL"
    )
    op.execute("ALTER TABLE bdc_prompt_template ADD COLUMN IF NOT EXISTS description VARCHAR(500)")
    op.execute("ALTER TABLE bdc_prompt_template ADD COLUMN IF NOT EXISTS system_prompt TEXT")
    op.execute(
        "UPDATE bdc_prompt_template "
        "SET system_prompt = COALESCE(system_prompt, content, '') "
        "WHERE system_prompt IS NULL"
    )
    op.execute("ALTER TABLE bdc_prompt_template ADD COLUMN IF NOT EXISTS user_prompt TEXT")
    op.execute(
        "ALTER TABLE bdc_prompt_template "
        "ADD COLUMN IF NOT EXISTS category VARCHAR(20) DEFAULT 'user'"
    )
    op.execute(
        "UPDATE bdc_prompt_template "
        "SET category = COALESCE("
        "category, "
        "CASE WHEN template_type IN ('system', 'user') THEN template_type ELSE 'user' END"
        ") "
        "WHERE category IS NULL"
    )
    op.execute(
        "ALTER TABLE bdc_prompt_template "
        "ADD COLUMN IF NOT EXISTS is_default BOOLEAN NOT NULL DEFAULT FALSE"
    )
    op.execute(
        "ALTER TABLE bdc_prompt_template "
        "ADD COLUMN IF NOT EXISTS is_active BOOLEAN NOT NULL DEFAULT TRUE"
    )
    op.execute(
        "ALTER TABLE bdc_prompt_template "
        "ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN NOT NULL DEFAULT FALSE"
    )
    op.execute("ALTER TABLE bdc_prompt_template ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP")
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_bdc_prompt_template_category "
        "ON bdc_prompt_template (category)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_bdc_prompt_template_is_deleted "
        "ON bdc_prompt_template (is_deleted)"
    )


def downgrade() -> None:
    pass
