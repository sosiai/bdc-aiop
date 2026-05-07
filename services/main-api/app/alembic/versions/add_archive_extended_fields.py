"""add archive batch category and business source fields

Revision ID: add_archive_extended_fields
Revises: 9c0a54914c78
Create Date: 2026-05-07

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "add_archive_extended_fields"
down_revision: Union[str, None] = "9c0a54914c78"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # bdc_archive_type: add exclude_keywords
    op.add_column(
        "bdc_archive_type",
        sa.Column("exclude_keywords", sa.JSON(), nullable=True),
    )

    # bdc_business_source: add imgno, instid, img_urls
    op.add_column(
        "bdc_business_source",
        sa.Column("imgno", sa.String(length=100), nullable=True),
    )
    op.add_column(
        "bdc_business_source",
        sa.Column("instid", sa.BigInteger(), nullable=True),
    )
    op.add_column(
        "bdc_business_source",
        sa.Column("img_urls", sa.String(length=500), nullable=True),
    )

    # bdc_archive_batch: add category
    op.add_column(
        "bdc_archive_batch",
        sa.Column("category", sa.String(length=20), nullable=True, server_default="registered"),
    )

    # Add indexes
    op.create_index("idx_business_source_imgno", "bdc_business_source", ["imgno"])
    op.create_index("idx_business_source_instid", "bdc_business_source", ["instid"])
    op.create_index("idx_archive_batch_category", "bdc_archive_batch", ["category"])


def downgrade() -> None:
    # Drop indexes
    op.drop_index("idx_business_source_imgno", table_name="bdc_business_source")
    op.drop_index("idx_business_source_instid", table_name="bdc_business_source")
    op.drop_index("idx_archive_batch_category", table_name="bdc_archive_batch")

    # Drop columns
    op.drop_column("bdc_archive_batch", "category")
    op.drop_column("bdc_business_source", "img_urls")
    op.drop_column("bdc_business_source", "instid")
    op.drop_column("bdc_business_source", "imgno")
    op.drop_column("bdc_archive_type", "exclude_keywords")