---
name: mysql-mcp
description: Build, install, configure, and safely use a secret-free MySQL MCP server. Use when setting up MySQL MCP access for Codex or another AI agent, documenting SSL/TLS options, configuring localhost versus remote MySQL connections, choosing Python libraries, or reviewing SQL tool safety.
---

# MySQL MCP

Use this skill to install, configure, verify, and safely operate the public `mysql-mcp-server` package.

The skill is the source of truth for agent-facing install and usage instructions.

## Install The Server

1. Clone or open the repo.
2. Create a Python 3.11+ virtual environment.
3. Install with `python -m pip install -e ".[dev]"`.
4. Configure Codex to run the server with the virtual environment's Python executable.
5. Configure connection settings through environment variables or MCP client config.
6. Restart Codex after changing inherited environment variables or MCP config.

Windows PowerShell install:

```powershell
git clone git@github.com:YOUR_ORG/mysql-mcp-server.git
cd mysql-mcp-server

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Use the venv Python in MCP config so Codex can import the installed package.
Do not rely on a global `python`; another package named `mysql_mcp_server` may already be installed globally and can cause misleading imports or test failures.

Local stdio run test:

```powershell
$env:MYSQL_MCP_HOST = '127.0.0.1'
$env:MYSQL_MCP_PORT = '3306'
$env:MYSQL_MCP_USER = 'app_user'
$env:MYSQL_MCP_PASSWORD = 'stored-outside-git'
$env:MYSQL_MCP_DATABASE = 'app_db'
$env:MYSQL_MCP_SSL = 'false'
$env:MYSQL_MCP_ALLOW_WRITES = 'false'

python -m mysql_mcp_server
```

The server uses MCP stdio transport by default.

## Libraries

Use:

- `mcp` for the FastMCP server and stdio transport.
- `pymysql` for MySQL connections.
- `cryptography` for TLS/auth support used by PyMySQL.
- `ruff`, `pytest`, and `pip-audit` for verification.

## Configuration

Required at startup:

```text
MYSQL_MCP_USER=app_user
MYSQL_MCP_PASSWORD=stored-outside-git
```

Connection settings:

```text
MYSQL_MCP_HOST=127.0.0.1
MYSQL_MCP_PORT=3306
MYSQL_MCP_DATABASE=app_db
```

`MYSQL_MCP_HOST` defaults to `127.0.0.1`. `MYSQL_MCP_PORT` defaults to `3306`. `MYSQL_MCP_DATABASE` is optional until a database-specific tool needs a database; pass a `database` argument to those tools when no default database is configured.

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

If `MYSQL_MCP_SSL=false` and the host is not localhost, `127.0.0.1`, `::1`, or a clearly documented local proxy endpoint, stop and surface the risk before querying.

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

## Install For Codex

Copy the skill package into Codex if the user wants future agents to discover this guidance:

```text
packages/mysql-mcp-codex-skill -> C:\Users\YOUR_USER\.codex\skills\mysql-mcp
packages/mysql-mcp-codex-skill -> ~/.codex/skills/mysql-mcp
```

Restart Codex after copying the skill.

Add the MCP server to Codex config. Prefer the absolute path to the repo virtual environment's Python executable. This avoids accidentally importing an unrelated globally installed `mysql_mcp_server` package.

Windows example:

```toml
[mcp_servers.mysql_mcp]
command = "C:/path/to/mysql-mcp-server/.venv/Scripts/python.exe"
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

macOS/Linux command path example:

```toml
command = "/path/to/mysql-mcp-server/.venv/bin/python"
```

## Use The Tools

Use tools in this sequence:

1. `get_connection_info` to confirm sanitized config. Check `password_set`, `ssl_enabled`, `ssl_verify`, and `allow_writes`.
2. `ping_db` to confirm the configured database is reachable.
3. `show_databases` when the target database is unclear.
4. `list_tables` before constructing queries.
5. `describe_table` before querying a table or planning writes.
6. `sql_query` for read-only SQL. Use `%s` placeholders and pass JSON in `params_json`.
7. `sql_execute` only for confirmed writes with `MYSQL_MCP_ALLOW_WRITES=true`.

`sql_query` should only accept queries whose first SQL keyword is `SELECT`, `SHOW`, `DESCRIBE`, `DESC`, or `EXPLAIN`. Reject `WITH` / CTE queries unless the server adds a real SQL parser, because `WITH` can lead into mutating statements.

Read query example:

```sql
SELECT id, email
FROM users
WHERE status = %s
LIMIT 10
```

`params_json` example:

```json
["active"]
```

Never print raw passwords or secret environment values. `get_connection_info` intentionally returns only `password_set`.

## Verify

Activate the repo virtual environment first, then run these from the repo:

```powershell
ruff check .
pytest
pip-audit .
```

`pip-audit` may need network access. If it cannot run, report the exact failure instead of claiming the audit passed.

## Troubleshooting

If Codex cannot import `mysql_mcp_server`, check that the MCP config `command` points to the repo virtual environment's Python executable.

If environment variables were changed after Codex started, restart Codex so the MCP child process inherits the new values.

If TLS certificate paths fail, verify the exact PEM path exists and is readable by the user running Codex. Do not replace a missing certificate with SSL verification disabled unless the user explicitly accepts that risk.

If `sql_execute` fails with writes disabled, that is expected fail-closed behavior. Enable writes only after explicit user confirmation.
