"""add user role table

Revision ID: 5f8a2b1c4d6e
Revises: 42c8f1a2d4e5
Create Date: 2026-04-02

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '5f8a2b1c4d6e'
down_revision = '42c8f1a2d4e5'
branch_labels = None
depends_on = None


def upgrade():
    # Create bdc_user_role table for direct user-role assignment
    op.create_table(
        'bdc_user_role',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('role_id', sa.Integer(), nullable=False),
        sa.Column('created_at', postgresql.TIMESTAMP(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['bdc_user.id'], name='fk_user_role_user'),
        sa.ForeignKeyConstraint(['role_id'], ['bdc_role.id'], name='fk_user_role_role'),
        sa.PrimaryKeyConstraint('id', name='pk_user_role'),
        sa.UniqueConstraint('user_id', 'role_id', name='uq_user_role_user_role'),
    )
    # Create indexes
    op.create_index('ix_user_role_user_id', 'bdc_user_role', ['user_id'])
    op.create_index('ix_user_role_role_id', 'bdc_user_role', ['role_id'])


def downgrade():
    op.drop_index('ix_user_role_role_id', table_name='bdc_user_role')
    op.drop_index('ix_user_role_user_id', table_name='bdc_user_role')
    op.drop_table('bdc_user_role')
