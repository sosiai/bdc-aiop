"""
外部数据库连接管理器

支持 Oracle, SQL Server, PostgreSQL, MySQL 数据库连接和查询
"""

import re
from typing import Any, Optional

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.pool import NullPool


class ExternalDatabaseManager:
    """外部数据库连接管理器"""

    # 数据库类型到驱动 URI 前缀的映射
    DB_URI_PREFIXES = {
        "oracle": "oracle+oracledb://",
        "sqlserver": "mssql+pyodbc://",
        "postgresql": "postgresql://",
        "mysql": "mysql+pymysql://",
    }

    def get_engine(self, datasource_config: dict) -> Engine:
        """
        根据数据源配置获取数据库引擎

        Args:
            datasource_config: 数据源配置字典，包含:
                - db_type: 数据库类型 (oracle/sqlserver/postgresql/mysql)
                - host: 主机地址
                - port: 端口
                - database_name: 数据库名
                - username: 用户名
                - password_enc: 加密后的密码 (需要解密或直接使用明文)
                - schema_name: Schema名称 (可选)
                - connection_url: 完整连接URL (可选，如果提供则优先使用)

        Returns:
            SQLAlchemy Engine 实例
        """
        db_type = datasource_config.get("db_type", "").lower()
        connection_url = datasource_config.get("connection_url")

        # 如果提供了完整的 connection_url，直接使用
        if connection_url:
            return create_engine(
                connection_url,
                poolclass=NullPool,
                hide_parameters=False,
            )

        # 否则根据配置构建连接 URL
        host = datasource_config.get("host", "localhost")
        port = datasource_config.get("port")
        database_name = datasource_config.get("database_name", "")
        username = datasource_config.get("username", "")
        # 注意: password_enc 可能是加密后的，需要调用方解密
        # 这里假设传入的是明文密码或已解密密码
        password = datasource_config.get("password_enc", "")

        if db_type not in self.DB_URI_PREFIXES:
            raise ValueError(f"不支持的数据库类型: {db_type}，支持的类型: {list(self.DB_URI_PREFIXES.keys())}")

        uri_prefix = self.DB_URI_PREFIXES[db_type]

        # 构建连接 URL
        if db_type == "oracle":
            # Oracle 使用 (host:port)/service_name 格式
            connection_url = f"{uri_prefix}{username}:{password}@{host}:{port}/{database_name}"
        elif db_type == "sqlserver":
            # SQL Server 使用 driver 名称
            connection_url = f"{uri_prefix}@{host},{port}/?database={database_name}&user={username}&password={password}"
        else:
            # PostgreSQL, MySQL 使用标准格式
            connection_url = f"{uri_prefix}{username}:{password}@{host}:{port}/{database_name}"

        return create_engine(
            connection_url,
            poolclass=NullPool,
            hide_parameters=False,
        )

    def execute_query(
        self,
        engine: Engine,
        sql: str,
        params: Optional[dict[str, Any]] = None,
    ) -> list[dict[str, Any]]:
        """
        执行查询并返回字典列表结果

        Args:
            engine: SQLAlchemy Engine
            sql: SQL 查询语句
            params: 查询参数

        Returns:
            字典列表，每行数据为一个字典
        """
        with engine.connect() as conn:
            result = conn.execute(text(sql), params or {})
            rows = result.fetchall()
            columns = result.keys()

            return [dict(zip(columns, row)) for row in rows]

    def parse_sql_aliases(self, sql: str) -> dict[str, str]:
        """
        解析 SQL SELECT 列表，提取列别名映射

        支持两种格式:
        - 列名 as 别名 (case insensitive)
        - 别名 (直接使用列名作为别名)

        Args:
            sql: SQL 语句

        Returns:
            别名到列名的映射字典 {alias: column_name}
        """
        aliases = {}

        # 提取 SELECT 和 FROM 之间的内容
        match = re.search(r"SELECT\s+(.*?)\s+FROM\s+", sql, re.IGNORECASE | re.DOTALL)
        if not match:
            return aliases

        select_clause = match.group(1)

        # 分割各列，处理逗号分隔
        columns = self._split_columns(select_clause)

        for col in columns:
            col = col.strip()
            if not col:
                continue

            # 检查 as 模式: 列名 as 别名
            as_match = re.match(r"(.+?)\s+as\s+(\w+)$", col, re.IGNORECASE)
            if as_match:
                column_expr = as_match.group(1).strip()
                alias = as_match.group(2).strip()
                aliases[alias.lower()] = column_expr
            else:
                # 没有 as，直接使用列名作为别名
                # 提取最后一部分作为名称（处理 table.column 格式）
                parts = col.split(".")
                simple_name = parts[-1].strip()
                aliases[simple_name.lower()] = col

        return aliases

    def validate_required_aliases(self, aliases: dict[str, str]) -> list[str]:
        """
        验证必需的别名是否存在

        Args:
            aliases: 别名字典

        Returns:
            缺失的必需别名列表（空列表表示验证通过）
        """
        required_aliases = ["business_id", "datasource", "division_id", "business_type"]
        missing = []

        for required in required_aliases:
            if required.lower() not in aliases:
                missing.append(required)

        return missing

    def inject_division_filter(self, sql: str, division_id: int, division_column: str = "division_id") -> str:
        """
        在 SQL 的 WHERE 条件中注入 division_id 过滤

        Args:
            sql: 原始 SQL 语句
            division_id: 区县 ID
            division_column: 分区列名

        Returns:
            修改后的 SQL 语句
        """
        # 检查是否已有 WHERE 子句
        where_match = re.search(r"\bWHERE\b", sql, re.IGNORECASE)

        if where_match:
            # 已有 WHERE，在其后添加 AND 条件
            # 在 WHERE 后的第一个条件前添加 division_id 过滤
            before_where = sql[:where_match.end()]
            after_where = sql[where_match.end():].strip()

            # 找到第一个 AND/OR 的位置
            logical_match = re.match(r"^\s*(AND|OR)\s+", after_where, re.IGNORECASE)
            if logical_match:
                # 在逻辑操作符后插入条件
                modified_sql = f"{before_where} {division_column} = :current_division_id AND {after_where}"
            else:
                # 直接在 WHERE 后添加条件
                modified_sql = f"{before_where} {division_column} = :current_division_id AND {after_where}"
        else:
            # 没有 WHERE，检查是否有 GROUP BY, ORDER BY, LIMIT 等子句
            clause_match = re.search(
                r"\b(GROUP BY|ORDER BY|LIMIT|OFFSET|FETCH)\b",
                sql,
                re.IGNORECASE,
            )
            if clause_match:
                # 在该子句前插入 WHERE
                pos = clause_match.start()
                modified_sql = f"{sql[:pos].strip()} WHERE {division_column} = :current_division_id {sql[pos:]}"
            else:
                # 追加 WHERE 条件
                modified_sql = f"{sql.strip()} WHERE {division_column} = :current_division_id"

        return modified_sql

    def _split_columns(self, select_clause: str) -> list[str]:
        """
        智能分割 SELECT 列列表，处理括号、字符串等

        Args:
            select_clause: SELECT 子句内容

        Returns:
            列字符串列表
        """
        columns = []
        current = []
        depth = 0
        in_string = False
        string_char = None

        i = 0
        while i < len(select_clause):
            char = select_clause[i]

            # 处理字符串
            if char in ("'", '"') and (i == 0 or select_clause[i - 1] != "\\"):
                if not in_string:
                    in_string = True
                    string_char = char
                elif char == string_char:
                    in_string = False
                    string_char = None

            # 处理括号
            if not in_string:
                if char == "(":
                    depth += 1
                elif char == ")":
                    depth -= 1
                elif char == "," and depth == 0:
                    columns.append("".join(current).strip())
                    current = []
                    i += 1
                    continue

            current.append(char)
            i += 1

        if current:
            columns.append("".join(current).strip())

        return columns


# 全局单例
external_db_manager = ExternalDatabaseManager()
