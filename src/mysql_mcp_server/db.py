from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from typing import Any

import pymysql
from pymysql.connections import Connection
from pymysql.cursors import DictCursor

from mysql_mcp_server.config import MySQLConfig

READ_ONLY_PREFIXES = (
    "select",
    "show",
    "describe",
    "desc",
    "explain",
)


def connect(config: MySQLConfig) -> Connection:
    return pymysql.connect(
        host=config.host,
        port=config.port,
        user=config.user,
        password=config.password,
        database=config.database,
        charset="utf8mb4",
        cursorclass=DictCursor,
        autocommit=True,
        ssl=config.ssl_context(),
        connect_timeout=config.connect_timeout,
        read_timeout=config.query_timeout,
        write_timeout=config.query_timeout,
    )


def parse_params(params_json: str | None) -> Sequence[Any] | Mapping[str, Any] | None:
    if not params_json:
        return None
    value = json.loads(params_json)
    if isinstance(value, list | tuple | dict):
        return value
    raise ValueError("params_json must decode to a JSON array or object")


def is_read_only_sql(query: str) -> bool:
    stripped = query.strip().lower()
    if not stripped.startswith(READ_ONLY_PREFIXES):
        return False
    if stripped.startswith("explain"):
        # EXPLAIN ANALYZE executes the statement it explains, and MySQL allows
        # it on multi-table UPDATE and DELETE, so it is not read-only.
        rest = stripped[len("explain") :].lstrip()
        if rest.startswith("analyze"):
            return False
    return True


def fetch_all(
    config: MySQLConfig,
    query: str,
    params_json: str | None = None,
    max_rows: int | None = None,
) -> dict[str, object]:
    if not is_read_only_sql(query):
        raise ValueError("sql_query only accepts read-only SQL")

    limit = max_rows if max_rows is not None else config.max_rows
    if limit < 1:
        raise ValueError("max_rows must be at least 1")

    params = parse_params(params_json)
    with connect(config) as conn, conn.cursor() as cursor:
        cursor.execute(query, params)
        rows = cursor.fetchmany(limit + 1)

    truncated = len(rows) > limit
    visible_rows = rows[:limit]
    return {
        "rows": visible_rows,
        "row_count": len(visible_rows),
        "truncated": truncated,
        "max_rows": limit,
    }


def execute(config: MySQLConfig, query: str, params_json: str | None = None) -> dict[str, object]:
    if not config.allow_writes:
        raise PermissionError("Writes are disabled. Set MYSQL_MCP_ALLOW_WRITES=true to enable.")

    params = parse_params(params_json)
    with connect(config) as conn, conn.cursor() as cursor:
        affected = cursor.execute(query, params)
        lastrowid = cursor.lastrowid

    return {
        "affected_rows": affected,
        "lastrowid": lastrowid,
    }
