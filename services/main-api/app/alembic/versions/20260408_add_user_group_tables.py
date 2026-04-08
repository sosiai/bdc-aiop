"""add user group tables

Revision ID: 20260408_add_user_group
Revises: 20260406
Create Date: 2026-04-08

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '20260408_add_user_group'
down_revision = '20260406'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create sequences first
    op.execute("CREATE SEQUENCE IF NOT EXISTS bdc_user_group_id_seq")
    op.execute("CREATE SEQUENCE IF NOT EXISTS bdc_user_user_group_id_seq")

    # Create bdc_user_group table
    op.create_table(
        'bdc_user_group',
        sa.Column('id', sa.BigInteger(), primary_key=True, server_default=sa.text("nextval('bdc_user_group_id_seq'::regclass)")),
        sa.Column('group_name', sa.String(length=100), nullable=False),
        sa.Column('group_code', sa.String(length=50), nullable=True),
        sa.Column('description', sa.String(length=500), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True, server_default='true'),
        sa.Column('created_by', sa.BigInteger(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
    )

    # Create bdc_user_user_group table
    op.create_table(
        'bdc_user_user_group',
        sa.Column('id', sa.BigInteger(), primary_key=True, server_default=sa.text("nextval('bdc_user_user_group_id_seq'::regclass)")),
        sa.Column('user_id', sa.BigInteger(), nullable=False),
        sa.Column('group_id', sa.BigInteger(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
    )

    # Create indexes
    op.create_index('ix_bdc_user_group_code', 'bdc_user_group', ['group_code'], unique=True)
    op.create_index('ix_bdc_user_user_group_user', 'bdc_user_user_group', ['user_id'], unique=False)
    op.create_index('ix_bdc_user_user_group_group', 'bdc_user_user_group', ['group_id'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_bdc_user_user_group_group', table_name='bdc_user_user_group')
    op.drop_index('ix_bdc_user_user_group_user', table_name='bdc_user_user_group')
    op.drop_index('ix_bdc_user_group_code', table_name='bdc_user_group')
    op.drop_table('bdc_user_user_group')
    op.drop_table('bdc_user_group')
    op.execute("DROP SEQUENCE IF EXISTS bdc_user_group_id_seq")
    op.execute("DROP SEQUENCE IF EXISTS bdc_user_user_group_id_seq")