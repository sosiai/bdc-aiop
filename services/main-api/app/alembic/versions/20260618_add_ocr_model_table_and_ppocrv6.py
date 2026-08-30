"""add ocr model table and ppocrv6 seed data

Revision ID: 20260618_add_ocr_model_table_and_ppocrv6
Revises: 20260508_add_ocr_review_workbench_menu
Create Date: 2026-06-18
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260618_add_ocr_model_table_and_ppocrv6"
down_revision: Union[str, None] = "20260508_add_ocr_review_workbench_menu"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 建表（如果不存在）
    conn = op.get_bind()
    exists = conn.execute(
        sa.text("SELECT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'bdc_ocr_model')")
    ).scalar()

    if not exists:
        op.create_table(
            "bdc_ocr_model",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("division_id", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("model_name", sa.String(100), nullable=False),
            sa.Column("provider", sa.String(20), nullable=False),
            sa.Column("endpoint_url", sa.String(500), nullable=True),
            sa.Column("request_headers", sa.JSON(), nullable=True),
            sa.Column("auth_type", sa.String(20), nullable=True),
            sa.Column("auth_config", sa.JSON(), nullable=True),
            sa.Column("timeout_seconds", sa.Integer(), nullable=False, server_default="30"),
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
            sa.Column("created_at", sa.DateTime(), nullable=True),
            sa.Column("updated_at", sa.DateTime(), nullable=True),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_bdc_ocr_model_provider", "bdc_ocr_model", ["provider"])

    # 插入 PP-OCRv6 模型记录
    op.execute("""
        INSERT INTO bdc_ocr_model (division_id, model_name, provider, endpoint_url, timeout_seconds, is_active, created_at, updated_at)
        SELECT 0, 'PP-OCRv6 Studio', 'ppocrv6', 'http://localhost:8765', 300, true, NOW(), NOW()
        WHERE NOT EXISTS (SELECT 1 FROM bdc_ocr_model WHERE provider = 'ppocrv6')
    """)


def downgrade() -> None:
    op.execute("DELETE FROM bdc_ocr_model WHERE provider = 'ppocrv6'")
    op.drop_index("ix_bdc_ocr_model_provider", table_name="bdc_ocr_model")
    op.drop_table("bdc_ocr_model")
