from __future__ import annotations

import pytest

from mysql_mcp_server.config import MySQLConfig


def test_default_ssl_is_disabled_for_localhost(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MYSQL_MCP_USER", "user")
    monkeypatch.setenv("MYSQL_MCP_PASSWORD", "password")
    monkeypatch.delenv("MYSQL_MCP_SSL", raising=False)

    config = MySQLConfig.from_env()

    assert config.host == "127.0.0.1"
    assert config.ssl_enabled is False
    assert config.ssl_context() is None


def test_invalid_boolean_is_explicit(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MYSQL_MCP_USER", "user")
    monkeypatch.setenv("MYSQL_MCP_PASSWORD", "password")
    monkeypatch.setenv("MYSQL_MCP_SSL", "maybe")

    with pytest.raises(ValueError, match="MYSQL_MCP_SSL must be a boolean"):
        MySQLConfig.from_env()


def test_missing_required_secret_is_explicit(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MYSQL_MCP_USER", "user")
    monkeypatch.delenv("MYSQL_MCP_PASSWORD", raising=False)

    with pytest.raises(ValueError, match="MYSQL_MCP_PASSWORD is required"):
        MySQLConfig.from_env()
