"""add rbac and menu tables

Revision ID: 20260405_rbac_menu
Revises: 20260405
Create Date: 2026-04-05

"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '20260405_rbac_menu'
down_revision = '20260405'
branch_labels = None
depends_on = None


def upgrade():
    # ============================================================================
    # 区县表 (bdc_division)
    # ============================================================================
    op.create_table(
        'bdc_division',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('division_code', sa.String(20), nullable=False),
        sa.Column('division_name', sa.String(100), nullable=False),
        sa.Column('parent_id', sa.Integer(), nullable=True),
        sa.Column('level', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('sort_order', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', postgresql.TIMESTAMP(), nullable=False),
        sa.Column('updated_at', postgresql.TIMESTAMP(), nullable=False),
        sa.PrimaryKeyConstraint('id', name='pk_division'),
        sa.UniqueConstraint('division_code', name='uq_division_code'),
    )
    op.create_index('ix_division_parent_id', 'bdc_division', ['parent_id'])
    op.create_index('ix_division_level', 'bdc_division', ['level'])

    # ============================================================================
    # 角色表 (bdc_role)
    # ============================================================================
    op.create_table(
        'bdc_role',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('role_code', sa.String(50), nullable=False),
        sa.Column('role_name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_system', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', postgresql.TIMESTAMP(), nullable=False),
        sa.Column('updated_at', postgresql.TIMESTAMP(), nullable=False),
        sa.PrimaryKeyConstraint('id', name='pk_role'),
        sa.UniqueConstraint('role_code', name='uq_role_code'),
    )
    op.create_index('ix_role_role_code', 'bdc_role', ['role_code'])

    # ============================================================================
    # 权限表 (bdc_permission)
    # ============================================================================
    op.create_table(
        'bdc_permission',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('perm_code', sa.String(100), nullable=False),
        sa.Column('perm_name', sa.String(100), nullable=False),
        sa.Column('resource_type', sa.String(50), nullable=False),
        sa.Column('action', sa.String(50), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(), nullable=False),
        sa.PrimaryKeyConstraint('id', name='pk_permission'),
        sa.UniqueConstraint('perm_code', name='uq_permission_code'),
    )
    op.create_index('ix_permission_perm_code', 'bdc_permission', ['perm_code'])
    op.create_index('ix_permission_resource_type', 'bdc_permission', ['resource_type'])

    # ============================================================================
    # 角色-权限关联表 (bdc_role_permission)
    # ============================================================================
    op.create_table(
        'bdc_role_permission',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('role_id', sa.Integer(), nullable=False),
        sa.Column('permission_id', sa.Integer(), nullable=False),
        sa.Column('created_at', postgresql.TIMESTAMP(), nullable=False),
        sa.ForeignKeyConstraint(['role_id'], ['bdc_role.id'], name='fk_role_permission_role'),
        sa.ForeignKeyConstraint(['permission_id'], ['bdc_permission.id'], name='fk_role_permission_permission'),
        sa.PrimaryKeyConstraint('id', name='pk_role_permission'),
        sa.UniqueConstraint('role_id', 'permission_id', name='uq_role_permission'),
    )
    op.create_index('ix_role_permission_role_id', 'bdc_role_permission', ['role_id'])
    op.create_index('ix_role_permission_permission_id', 'bdc_role_permission', ['permission_id'])

    # ============================================================================
    # 用户-区县关联表 (bdc_user_division)
    # ============================================================================
    op.create_table(
        'bdc_user_division',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('division_id', sa.Integer(), nullable=False),
        sa.Column('role_id', sa.Integer(), nullable=True),
        sa.Column('is_primary', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', postgresql.TIMESTAMP(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['bdc_user.id'], name='fk_user_division_user'),
        sa.ForeignKeyConstraint(['division_id'], ['bdc_division.id'], name='fk_user_division_division'),
        sa.ForeignKeyConstraint(['role_id'], ['bdc_role.id'], name='fk_user_division_role'),
        sa.PrimaryKeyConstraint('id', name='pk_user_division'),
        sa.UniqueConstraint('user_id', 'division_id', name='uq_user_division'),
    )
    op.create_index('ix_user_division_user_id', 'bdc_user_division', ['user_id'])
    op.create_index('ix_user_division_division_id', 'bdc_user_division', ['division_id'])

    # ============================================================================
    # 菜单表 (bdc_menu)
    # ============================================================================
    op.create_table(
        'bdc_menu',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('parent_id', sa.Integer(), nullable=True),
        sa.Column('name', sa.String(50), nullable=False),
        sa.Column('code', sa.String(50), nullable=False),
        sa.Column('path', sa.String(255), nullable=True),
        sa.Column('component', sa.String(255), nullable=True),
        sa.Column('icon', sa.String(50), nullable=True),
        sa.Column('order_num', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('menu_type', sa.String(20), nullable=False, server_default='menu'),
        sa.Column('is_visible', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('is_cache', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('is_affix', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(), nullable=False),
        sa.Column('updated_at', postgresql.TIMESTAMP(), nullable=False),
        sa.PrimaryKeyConstraint('id', name='pk_menu'),
        sa.UniqueConstraint('code', name='uq_menu_code'),
    )
    op.create_index('ix_menu_parent_id', 'bdc_menu', ['parent_id'])
    op.create_index('ix_menu_order_num', 'bdc_menu', ['order_num'])

    # ============================================================================
    # 角色-菜单关联表 (bdc_role_menu)
    # ============================================================================
    op.create_table(
        'bdc_role_menu',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('role_id', sa.Integer(), nullable=False),
        sa.Column('menu_id', sa.Integer(), nullable=False),
        sa.Column('created_at', postgresql.TIMESTAMP(), nullable=False),
        sa.ForeignKeyConstraint(['role_id'], ['bdc_role.id'], name='fk_role_menu_role'),
        sa.ForeignKeyConstraint(['menu_id'], ['bdc_menu.id'], name='fk_role_menu_menu'),
        sa.PrimaryKeyConstraint('id', name='pk_role_menu'),
        sa.UniqueConstraint('role_id', 'menu_id', name='uq_role_menu'),
    )
    op.create_index('ix_role_menu_role_id', 'bdc_role_menu', ['role_id'])
    op.create_index('ix_role_menu_menu_id', 'bdc_role_menu', ['menu_id'])


def downgrade():
    # Drop role_menu
    op.drop_index('ix_role_menu_menu_id', table_name='bdc_role_menu')
    op.drop_index('ix_role_menu_role_id', table_name='bdc_role_menu')
    op.drop_table('bdc_role_menu')

    # Drop menu
    op.drop_index('ix_menu_order_num', table_name='bdc_menu')
    op.drop_index('ix_menu_parent_id', table_name='bdc_menu')
    op.drop_table('bdc_menu')

    # Drop user_division
    op.drop_index('ix_user_division_division_id', table_name='bdc_user_division')
    op.drop_index('ix_user_division_user_id', table_name='bdc_user_division')
    op.drop_table('bdc_user_division')

    # Drop role_permission
    op.drop_index('ix_role_permission_permission_id', table_name='bdc_role_permission')
    op.drop_index('ix_role_permission_role_id', table_name='bdc_role_permission')
    op.drop_table('bdc_role_permission')

    # Drop permission
    op.drop_index('ix_permission_resource_type', table_name='bdc_permission')
    op.drop_index('ix_permission_perm_code', table_name='bdc_permission')
    op.drop_table('bdc_permission')

    # Drop role
    op.drop_index('ix_role_role_code', table_name='bdc_role')
    op.drop_table('bdc_role')

    # Drop division
    op.drop_index('ix_division_level', table_name='bdc_division')
    op.drop_index('ix_division_parent_id', table_name='bdc_division')
    op.drop_table('bdc_division')
