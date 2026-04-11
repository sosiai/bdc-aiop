"""add data governance tables

Revision ID: 20260405
Revises: 5f8a2b1c4d6e
Create Date: 2026-04-05

"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '20260405'
down_revision = '5f8a2b1c4d6e'
branch_labels = None
depends_on = None


def upgrade():
    # ============================================================================
    # 数据源配置表 (bdc_data_source)
    # ============================================================================
    op.create_table(
        'bdc_data_source',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('division_id', sa.Integer(), nullable=True),
        sa.Column('is_public', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('db_type', sa.String(20), nullable=False),
        sa.Column('host', sa.String(255), nullable=False),
        sa.Column('port', sa.Integer(), nullable=False),
        sa.Column('database_name', sa.String(100), nullable=False),
        sa.Column('username', sa.String(100), nullable=False),
        sa.Column('password_enc', sa.String(500), nullable=False),
        sa.Column('connection_url', sa.String(500), nullable=True),
        sa.Column('schema_name', sa.String(100), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('last_test_at', postgresql.TIMESTAMP(), nullable=True),
        sa.Column('last_test_status', sa.String(20), nullable=True),
        sa.Column('created_by', sa.Integer(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', postgresql.TIMESTAMP(), nullable=False, server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id', name='pk_data_source'),
    )
    op.create_index('ix_data_source_division_id', 'bdc_data_source', ['division_id'])
    op.create_index('ix_data_source_is_public', 'bdc_data_source', ['is_public'])

    # ============================================================================
    # 数据源 SQL 模板表 (bdc_data_source_sql)
    # ============================================================================
    op.create_table(
        'bdc_data_source_sql',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('data_source_id', sa.Integer(), nullable=False),
        sa.Column('source_type', sa.String(20), nullable=False),
        sa.Column('archive_type', sa.String(50), nullable=False),
        sa.Column('sql_template', sa.Text(), nullable=False),
        sa.Column('params_schema', postgresql.JSON(), nullable=True),
        sa.Column('result_schema', postgresql.JSON(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', postgresql.TIMESTAMP(), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', postgresql.TIMESTAMP(), nullable=False, server_default=sa.text('NOW()')),
        sa.ForeignKeyConstraint(['data_source_id'], ['bdc_data_source.id'], name='fk_data_source_sql_datasource'),
        sa.PrimaryKeyConstraint('id', name='pk_data_source_sql'),
    )
    op.create_index('ix_data_source_sql_data_source_id', 'bdc_data_source_sql', ['data_source_id'])
    op.create_index('ix_data_source_sql_source_type', 'bdc_data_source_sql', ['source_type', 'archive_type'])

    # ============================================================================
    # 提示词模板表 (bdc_prompt_template)
    # ============================================================================
    op.create_table(
        'bdc_prompt_template',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('template_name', sa.String(100), nullable=False),
        sa.Column('template_type', sa.String(20), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('archive_type', sa.String(50), nullable=True),
        sa.Column('is_public', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('division_id', sa.Integer(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_by', sa.Integer(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', postgresql.TIMESTAMP(), nullable=False, server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id', name='pk_prompt_template'),
    )
    op.create_index('ix_prompt_template_template_type', 'bdc_prompt_template', ['template_type'])
    op.create_index('ix_prompt_template_archive_type', 'bdc_prompt_template', ['archive_type'])

    # ============================================================================
    # 接口配置表 (bdc_interface_config)
    # ============================================================================
    op.create_table(
        'bdc_interface_config',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('interface_code', sa.String(50), nullable=False),
        sa.Column('interface_name', sa.String(100), nullable=False),
        sa.Column('interface_type', sa.String(20), nullable=False),
        sa.Column('endpoint_url', sa.String(500), nullable=False),
        sa.Column('request_method', sa.String(10), nullable=False, server_default='POST'),
        sa.Column('request_headers', postgresql.JSON(), nullable=True),
        sa.Column('auth_type', sa.String(20), nullable=True),
        sa.Column('auth_config', postgresql.JSON(), nullable=True),
        sa.Column('timeout_seconds', sa.Integer(), nullable=False, server_default='30'),
        sa.Column('retry_count', sa.Integer(), nullable=False, server_default='3'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', postgresql.TIMESTAMP(), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', postgresql.TIMESTAMP(), nullable=False, server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id', name='pk_interface_config'),
        sa.UniqueConstraint('interface_code', name='uq_interface_config_code'),
    )
    op.create_index('ix_interface_config_interface_type', 'bdc_interface_config', ['interface_type'])


def downgrade():
    op.drop_index('ix_interface_config_interface_type', table_name='bdc_interface_config')
    op.drop_table('bdc_interface_config')

    op.drop_index('ix_prompt_template_archive_type', table_name='bdc_prompt_template')
    op.drop_index('ix_prompt_template_template_type', table_name='bdc_prompt_template')
    op.drop_table('bdc_prompt_template')

    op.drop_index('ix_data_source_sql_source_type', table_name='bdc_data_source_sql')
    op.drop_index('ix_data_source_sql_data_source_id', table_name='bdc_data_source_sql')
    op.drop_table('bdc_data_source_sql')

    op.drop_index('ix_data_source_is_public', table_name='bdc_data_source')
    op.drop_index('ix_data_source_division_id', table_name='bdc_data_source')
    op.drop_table('bdc_data_source')
