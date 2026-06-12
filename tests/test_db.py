from __future__ import annotations

import pytest

from mysql_mcp_server.db import is_read_only_sql, parse_params


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("SELECT 1", True),
        (" show tables", True),
        ("WITH recent AS (SELECT 1) SELECT * FROM recent", False),
        ("EXPLAIN SELECT * FROM users", True),
        ("EXPLAIN ANALYZE SELECT * FROM users", False),
        ("explain  analyze update users set active = 0", False),
        ("UPDATE users SET active = 0", False),
        ("DELETE FROM users", False),
    ],
)
def test_read_only_detection(query: str, expected: bool) -> None:
    assert is_read_only_sql(query) is expected


def test_parse_params_requires_array_or_object() -> None:
    with pytest.raises(ValueError, match="JSON array or object"):
        parse_params('"not-valid"')


def test_parse_params_accepts_array() -> None:
    assert parse_params('["active", 10]') == ["active", 10]
