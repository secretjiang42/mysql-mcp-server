from __future__ import annotations

import json
from typing import Any

from mcp.server.fastmcp import FastMCP

from mysql_mcp_server.config import MySQLConfig
from mysql_mcp_server.db import connect, execute, fetch_all

mcp = FastMCP("MySQL MCP Server")


def _config() -> MySQLConfig:
    return MySQLConfig.from_env()


@mcp.tool()
def ping() -> dict[str, str]:
    """Verify that the MCP server process is running."""
    return {"status": "ok"}


@mcp.tool()
def get_connection_info() -> dict[str, object]:
    """Return sanitized MySQL connection settings without exposing secrets."""
    return _config().sanitized()


@mcp.tool()
def ping_db() -> dict[str, object]:
    """Verify that the configured MySQL database is reachable."""
    config = _config()
    with connect(config) as conn, conn.cursor() as cursor:
        cursor.execute("SELECT 1 AS ok")
        row = cursor.fetchone()
    return {"status": "ok", "result": row}


@mcp.tool()
def show_databases() -> dict[str, object]:
    """List databases visible to the configured MySQL user."""
    return fetch_all(_config(), "SHOW DATABASES")


@mcp.tool()
def list_tables(database: str | None = None) -> dict[str, object]:
    """List tables in the selected database or configured default database."""
    config = _config()
    db_name = database or config.database
    if not db_name:
        raise ValueError("database is required when MYSQL_MCP_DATABASE is not set")

    query = """
        SELECT TABLE_SCHEMA, TABLE_NAME, TABLE_TYPE
        FROM information_schema.TABLES
        WHERE TABLE_SCHEMA = %s
        ORDER BY TABLE_NAME
    """
    return fetch_all(config, query, params_json=json.dumps([db_name]), max_rows=config.max_rows)


@mcp.tool()
def describe_table(table_name: str, database: str | None = None) -> dict[str, object]:
    """Describe columns for one table in the selected or configured database."""
    config = _config()
    db_name = database or config.database
    if not db_name:
        raise ValueError("database is required when MYSQL_MCP_DATABASE is not set")

    query = """
        SELECT
            COLUMN_NAME,
            COLUMN_TYPE,
            IS_NULLABLE,
            COLUMN_DEFAULT,
            COLUMN_KEY,
            EXTRA,
            COLUMN_COMMENT
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = %s
          AND TABLE_NAME = %s
        ORDER BY ORDINAL_POSITION
    """
    return fetch_all(config, query, params_json=json.dumps([db_name, table_name]))


@mcp.tool()
def sql_query(
    query: str,
    params_json: str | None = None,
    max_rows: int | None = None,
) -> dict[str, object]:
    """Run a parameterized read-only SQL query with optional JSON parameters."""
    return fetch_all(_config(), query, params_json=params_json, max_rows=max_rows)


@mcp.tool()
def sql_execute(query: str, params_json: str | None = None) -> dict[str, Any]:
    """Run parameterized write SQL only when MYSQL_MCP_ALLOW_WRITES=true."""
    return execute(_config(), query, params_json=params_json)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
