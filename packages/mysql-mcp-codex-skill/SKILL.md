---
name: mysql-mcp
description: Build, install, configure, and safely use a secret-free MySQL MCP server. Use when setting up MySQL MCP access for Codex or another AI agent, documenting SSL/TLS options, configuring localhost versus remote MySQL connections, choosing Python libraries, or reviewing SQL tool safety.
---

# MySQL MCP

Use this skill to install or operate the public `mysql-mcp-server` package.

## Install

1. Clone or open the repo.
2. Create a Python 3.11+ virtual environment.
3. Install with `python -m pip install -e ".[dev]"`.
4. Configure connection settings through environment variables or MCP client config.
5. Restart the MCP client after changing inherited environment variables.

## Libraries

Use:

- `mcp` for the FastMCP server and stdio transport.
- `pymysql` for MySQL connections.
- `cryptography` for TLS/auth support used by PyMySQL.
- `ruff`, `pytest`, and `pip-audit` for verification.

## Configuration

Required variables:

```text
MYSQL_MCP_HOST=127.0.0.1
MYSQL_MCP_PORT=3306
MYSQL_MCP_USER=app_user
MYSQL_MCP_PASSWORD=stored-outside-git
MYSQL_MCP_DATABASE=app_db
```

Security variables:

```text
MYSQL_MCP_SSL=false
MYSQL_MCP_SSL_VERIFY=true
MYSQL_MCP_SSL_CA_CERT=
MYSQL_MCP_SSL_CAPATH=
MYSQL_MCP_SSL_CLIENT_CERT=
MYSQL_MCP_SSL_CLIENT_KEY=
MYSQL_MCP_ALLOW_WRITES=false
MYSQL_MCP_MAX_ROWS=200
```

Default SSL off only for localhost, local tunnels, or managed local proxies. For direct remote MySQL, set `MYSQL_MCP_SSL=true` and keep `MYSQL_MCP_SSL_VERIFY=true`.

## PEM Files

Never commit PEM, key, certificate, `.env`, or local credential files.

Recommended PEM locations:

```text
C:\Users\YOUR_USER\.mysql-certs\ca.pem
C:\Users\YOUR_USER\.mysql-certs\client-cert.pem
C:\Users\YOUR_USER\.mysql-certs\client-key.pem
~/.mysql-certs/ca.pem
~/.mysql-certs/client-cert.pem
~/.mysql-certs/client-key.pem
```

Use `MYSQL_MCP_SSL_CA_CERT` for a CA bundle. Use `MYSQL_MCP_SSL_CLIENT_CERT` and `MYSQL_MCP_SSL_CLIENT_KEY` only when the MySQL provider requires mutual TLS.

## Agent Safety

Prefer read-only workflows:

1. Call `get_connection_info`; confirm `password_set` only, never ask to print the password.
2. Call `ping_db`.
3. Use `list_tables` and `describe_table` before writing SQL.
4. Use `sql_query` with `%s` placeholders and `params_json`.
5. Treat `sql_execute` as unavailable unless the user explicitly enabled writes and confirmed the exact database, tables, and target rows.

If SSL is disabled for a non-local host, surface the risk before querying. Do not silently continue for a remote direct database connection unless the user accepts that risk.

## Codex Config Example

```toml
[mcp_servers.mysql_mcp]
command = "python"
args = ["-m", "mysql_mcp_server"]
startup_timeout_sec = 30

[mcp_servers.mysql_mcp.env]
MYSQL_MCP_HOST = "127.0.0.1"
MYSQL_MCP_PORT = "3306"
MYSQL_MCP_USER = "app_user"
MYSQL_MCP_DATABASE = "app_db"
MYSQL_MCP_SSL = "false"
MYSQL_MCP_ALLOW_WRITES = "false"
```

Keep `MYSQL_MCP_PASSWORD` in a local secret manager or inherited environment, not in committed repo files.
