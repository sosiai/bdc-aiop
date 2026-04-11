"""Fix PlatformUser schema to match model

The bdc_user table has:
- id: bigint (should be uuid)
- password_hash (should be hashed_password)

Revision ID: 42c8f1a2d4e5
Revises: aed209248636
Create Date: 2026-03-25

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '42c8f1a2d4e5'
down_revision = 'aed209248636'
branch_labels = None
depends_on = None


def upgrade():
    # Step 1: Drop foreign key constraints that depend on bdc_user.id
    # These constraints reference bdc_user.id with bigint type
    op.drop_constraint('fk_task_created_by', 'bdc_ocr_task', type_='foreignkey')
    op.drop_constraint('fk_validation_validated_by', 'bdc_template_validation', type_='foreignkey')
    op.drop_constraint('fk_validation_created_by', 'bdc_template_validation', type_='foreignkey')
    op.drop_constraint('fk_user_division_user', 'bdc_user_division', type_='foreignkey')

    # Step 2: Rename password_hash to hashed_password
    op.alter_column('bdc_user', 'password_hash', new_column_name='hashed_password')

    # Step 3: Add a temporary column for the new UUID id
    op.add_column('bdc_user', sa.Column('new_id', postgresql.UUID(as_uuid=True), nullable=True))

    # Step 4: Generate UUIDs for existing users
    op.execute('UPDATE bdc_user SET new_id = uuid_generate_v4() WHERE new_id IS NULL')

    # Step 5: Make the new column not nullable
    op.alter_column('bdc_user', 'new_id', nullable=False)

    # Step 6: Drop the old id column
    op.drop_column('bdc_user', 'id')

    # Step 7: Rename new_id to id
    op.alter_column('bdc_user', 'new_id', new_column_name='id')

    # Step 8: Recreate primary key constraint
    op.create_primary_key('bdc_user_pkey', 'bdc_user', ['id'])

    # Step 9: Update dependent tables to use UUID and recreate foreign keys
    # First, add new UUID columns to dependent tables
    op.add_column('bdc_ocr_task', sa.Column('new_created_by', postgresql.UUID(as_uuid=True), nullable=True))
    op.add_column('bdc_template_validation', sa.Column('new_validated_by', postgresql.UUID(as_uuid=True), nullable=True))
    op.add_column('bdc_template_validation', sa.Column('new_created_by', postgresql.UUID(as_uuid=True), nullable=True))
    op.add_column('bdc_user_division', sa.Column('new_user_id', postgresql.UUID(as_uuid=True), nullable=True))

    # Update the new columns with UUIDs from bdc_user
    op.execute('UPDATE bdc_ocr_task SET new_created_by = (SELECT id FROM bdc_user WHERE username = (SELECT username FROM bdc_user WHERE id = bdc_ocr_task.created_by))')
    op.execute('UPDATE bdc_template_validation SET new_validated_by = (SELECT id FROM bdc_user WHERE username = (SELECT username FROM bdc_user WHERE id = bdc_template_validation.validated_by))')
    op.execute('UPDATE bdc_template_validation SET new_created_by = (SELECT id FROM bdc_user WHERE username = (SELECT username FROM bdc_user WHERE id = bdc_template_validation.created_by))')
    op.execute('UPDATE bdc_user_division SET new_user_id = (SELECT id FROM bdc_user WHERE username = (SELECT username FROM bdc_user WHERE id = bdc_user_division.user_id))')

    # Drop old columns
    op.drop_column('bdc_ocr_task', 'created_by')
    op.drop_column('bdc_template_validation', 'validated_by')
    op.drop_column('bdc_template_validation', 'created_by')
    op.drop_column('bdc_user_division', 'user_id')

    # Rename new columns
    op.alter_column('bdc_ocr_task', 'new_created_by', new_column_name='created_by')
    op.alter_column('bdc_template_validation', 'new_validated_by', new_column_name='validated_by')
    op.alter_column('bdc_template_validation', 'new_created_by', new_column_name='created_by')
    op.alter_column('bdc_user_division', 'new_user_id', new_column_name='user_id')

    # Recreate foreign key constraints
    op.create_foreign_key('fk_task_created_by', 'bdc_ocr_task', 'bdc_user', ['created_by'], ['id'])
    op.create_foreign_key('fk_validation_validated_by', 'bdc_template_validation', 'bdc_user', ['validated_by'], ['id'])
    op.create_foreign_key('fk_validation_created_by', 'bdc_template_validation', 'bdc_user', ['created_by'], ['id'])
    op.create_foreign_key('fk_user_division_user', 'bdc_user_division', 'bdc_user', ['user_id'], ['id'])


def downgrade():
    # This is a one-way migration - downgrade is not supported
    raise NotImplementedError("Downgrade not supported - this is a schema fix migration")
