"""
OCR 标准值回查用外部数据库客户端
"""

from __future__ import annotations

import re
from typing import Any

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.pool import NullPool


_IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_$.]*$")


def validate_identifier(value: str, field_name: str) -> str:
    value = (value or "").strip()
    if not value or not _IDENTIFIER_RE.fullmatch(value):
        raise ValueError(f"{field_name} 非法: {value!r}")
    return value


class ExternalDatabaseManager:
    DB_URI_PREFIXES = {
        "oracle": "oracle+oracledb://",
        "sqlserver": "mssql+pyodbc://",
        "postgresql": "postgresql://",
        "mysql": "mysql+pymysql://",
    }

    def get_engine(self, datasource_config: dict[str, Any]) -> Engine:
        db_type = str(datasource_config.get("db_type", "")).lower()
        connection_url = datasource_config.get("connection_url")
        if connection_url:
            return create_engine(connection_url, poolclass=NullPool, hide_parameters=False)

        if db_type not in self.DB_URI_PREFIXES:
            raise ValueError(f"不支持的数据库类型: {db_type}")

        host = datasource_config.get("host", "localhost")
        port = datasource_config.get("port")
        database_name = datasource_config.get("database_name", "")
        username = datasource_config.get("username", "")
        password = datasource_config.get("password_enc", "")
        uri_prefix = self.DB_URI_PREFIXES[db_type]

        if db_type == "oracle":
            connection_url = f"{uri_prefix}{username}:{password}@{host}:{port}/{database_name}"
        elif db_type == "sqlserver":
            connection_url = f"{uri_prefix}@{host},{port}/?database={database_name}&user={username}&password={password}"
        else:
            connection_url = f"{uri_prefix}{username}:{password}@{host}:{port}/{database_name}"

        return create_engine(connection_url, poolclass=NullPool, hide_parameters=False)

    def lookup_one(
        self,
        datasource_config: dict[str, Any],
        table_name: str,
        lookup_field: str,
        lookup_key_column: str,
        lookup_key: Any,
    ) -> Any:
        table_name = validate_identifier(table_name, "lookup_table")
        lookup_field = validate_identifier(lookup_field, "lookup_field")
        lookup_key_column = validate_identifier(lookup_key_column, "lookup_key_column")

        engine = self.get_engine(datasource_config)
        try:
            dialect_name = engine.dialect.name.lower()
            if dialect_name.startswith("oracle"):
                sql = (
                    f"SELECT {lookup_field} AS lookup_value "
                    f"FROM {table_name} "
                    f"WHERE {lookup_key_column} = :lookup_key "
                    f"FETCH FIRST 1 ROWS ONLY"
                )
            elif dialect_name.startswith("mssql"):
                sql = (
                    f"SELECT TOP 1 {lookup_field} AS lookup_value "
                    f"FROM {table_name} "
                    f"WHERE {lookup_key_column} = :lookup_key"
                )
            else:
                sql = (
                    f"SELECT {lookup_field} AS lookup_value "
                    f"FROM {table_name} "
                    f"WHERE {lookup_key_column} = :lookup_key "
                    f"LIMIT 1"
                )
            with engine.connect() as conn:
                row = conn.execute(text(sql), {"lookup_key": lookup_key}).mappings().first()
                if not row:
                    return None
                return row.get("lookup_value")
        finally:
            engine.dispose()


external_db_manager = ExternalDatabaseManager()
