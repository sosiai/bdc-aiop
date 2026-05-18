"""add field_type_class and is_select to bdc_ocr_result_fields

Revision ID: 011_add_field_type_class_and_is_select
Revises: 010_add_review_fields_to_ocr_results
Create Date: 2026-05-18
"""

from typing import Sequence, Union

from alembic import op


revision: str = "011_add_field_type_class_and_is_select"
down_revision: Union[str, None] = "010_add_review_fields_to_ocr_results"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # field_type_class: 1=房屋信息, 2=权利人信息, 3=权证及业务信息, 4=宗地信息 (from bdc_ocr_v1.7)
    op.add_column(
        "bdc_ocr_result_fields",
        op.Column("field_type_class", op.INTEGER(), nullable=True),
    )
    op.create_index(
        "ix_bdc_ocr_result_fields_field_type_class",
        "bdc_ocr_result_fields",
        ["field_type_class"],
    )

    # is_select: 0=未选, 1=最优, 2=同档案类型重复项
    op.add_column(
        "bdc_ocr_result_fields",
        op.Column("is_select", op.INTEGER(), nullable=False, server_default="0"),
    )
    op.create_index(
        "ix_bdc_ocr_result_fields_is_select",
        "bdc_ocr_result_fields",
        ["is_select"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_bdc_ocr_result_fields_is_select", "bdc_ocr_result_fields"
    )
    op.drop_column("bdc_ocr_result_fields", "is_select")
    op.drop_index(
        "ix_bdc_ocr_result_fields_field_type_class", "bdc_ocr_result_fields"
    )
    op.drop_column("bdc_ocr_result_fields", "field_type_class")