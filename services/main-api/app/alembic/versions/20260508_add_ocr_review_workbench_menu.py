"""add ocr review workbench menu

Revision ID: 20260508_add_ocr_review_workbench_menu
Revises: 20260508_add_rbac_soft_delete_columns
Create Date: 2026-05-08
"""

from typing import Sequence, Union

from alembic import op


revision: str = "20260508_add_ocr_review_workbench_menu"
down_revision: Union[str, None] = "20260508_add_rbac_soft_delete_columns"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO bdc_permission (
            perm_code, perm_name, resource_type, action, description, created_at, updated_at
        )
        VALUES (
            'ocr:review:audit',
            '审阅OCR结果',
            'ocr',
            'audit',
            '审阅OCR识别结果工作台',
            NOW(),
            NOW()
        )
        ON CONFLICT (perm_code) DO UPDATE
        SET perm_name = EXCLUDED.perm_name,
            resource_type = EXCLUDED.resource_type,
            action = EXCLUDED.action,
            description = EXCLUDED.description
        """
    )

    op.execute(
        """
        INSERT INTO bdc_menu (
            name, code, path, component, icon, order_num, menu_type,
            parent_id, is_visible, is_cache, is_affix, description, created_at, updated_at
        )
        VALUES (
            '审阅工作台',
            'ocr-review-workbench',
            '/data-governance/ocr/review-workbench',
            '/data-governance/ocr/review-workbench/index',
            'ClipboardCheck',
            4,
            'menu',
            (SELECT id FROM bdc_menu WHERE code = 'ocr' LIMIT 1),
            true,
            false,
            false,
            'OCR识别结果审阅工作台',
            NOW(),
            NOW()
        )
        ON CONFLICT (code) DO UPDATE
        SET name = EXCLUDED.name,
            path = EXCLUDED.path,
            component = EXCLUDED.component,
            icon = EXCLUDED.icon,
            order_num = EXCLUDED.order_num,
            menu_type = EXCLUDED.menu_type,
            parent_id = EXCLUDED.parent_id,
            is_visible = EXCLUDED.is_visible,
            is_cache = EXCLUDED.is_cache,
            is_affix = EXCLUDED.is_affix,
            description = EXCLUDED.description,
            updated_at = EXCLUDED.updated_at
        """
    )

    op.execute(
        """
        INSERT INTO bdc_role_permission (role_id, permission_id, created_at)
        SELECT r.id, p.id, NOW()
        FROM bdc_role r
        JOIN bdc_permission p ON p.perm_code = 'ocr:review:audit'
        WHERE r.role_code IN ('CITY_ADMIN', 'OPERATOR')
        ON CONFLICT DO NOTHING
        """
    )

    op.execute(
        """
        INSERT INTO bdc_role_menu (role_id, menu_id, created_at)
        SELECT r.id, m.id, NOW()
        FROM bdc_role r
        JOIN bdc_menu m ON m.code = 'ocr-review-workbench'
        WHERE r.role_code IN ('SUPER_ADMIN', 'CITY_ADMIN', 'OPERATOR')
        ON CONFLICT DO NOTHING
        """
    )


def downgrade() -> None:
    pass
