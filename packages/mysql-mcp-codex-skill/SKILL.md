---
name: mysql-mcp
description: Build, install, configure, and safely use a reusable MySQL MCP server. Use when setting up MySQL MCP access for Codex or another AI agent, documenting SSL/TLS options, configuring localhost versus remote MySQL connections, choosing Python libraries, or reviewing SQL tool safety.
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
git clone https://github.com/secretjiang42/mysql-mcp-server.git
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
MYSQL_MCP_CONNECT_TIMEOUT=10
MYSQL_MCP_QUERY_TIMEOUT=30
```

Timeouts are in seconds. The query timeout applies to each read/write on the connection so runaway queries fail instead of hanging the tool call.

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

Install the skill package into Codex if the user wants future agents to discover this guidance. Install the whole folder, not just the contents of `SKILL.md`.

```text
packages/mysql-mcp-codex-skill -> C:\Users\YOUR_USER\.codex\skills\mysql-mcp
packages/mysql-mcp-codex-skill -> ~/.codex/skills/mysql-mcp
```

Windows PowerShell example:

```powershell
$repo = 'C:\path\to\mysql-mcp-server'
$skills = "$env:USERPROFILE\.codex\skills"
New-Item -ItemType Directory -Force -Path $skills | Out-Null
Copy-Item `
  -LiteralPath "$repo\packages\mysql-mcp-codex-skill" `
  -Destination "$skills\mysql-mcp" `
  -Recurse
```

macOS/Linux example:

```bash
mkdir -p ~/.codex/skills
cp -R /path/to/mysql-mcp-server/packages/mysql-mcp-codex-skill ~/.codex/skills/mysql-mcp
```

Restart Codex after installing the skill so the skill metadata is loaded.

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

`sql_query` should only accept queries whose first SQL keyword is `SELECT`, `SHOW`, `DESCRIBE`, `DESC`, or `EXPLAIN`. Reject `WITH` / CTE queries unless the server adds a real SQL parser, because `WITH` can lead into mutating statements. Reject `EXPLAIN ANALYZE` because MySQL executes the analyzed statement, which can mutate data when it is an `UPDATE` or `DELETE`.

### Basic Health Checks

Call `ping` first when checking whether the MCP server process is alive.

Expected result shape:

```json
{"status": "ok"}
```

Call `get_connection_info` before database work. Confirm it returns sanitized config only:

```json
{
  "host": "127.0.0.1",
  "port": 3306,
  "user": "app_user",
  "database": "app_db",
  "password_set": true,
  "ssl_enabled": false,
  "ssl_verify": true,
  "allow_writes": false,
  "max_rows": 200
}
```

Do not ask for, print, log, or infer the raw password. `password_set` is enough.

Call `ping_db` to confirm the MySQL login and network path:

```json
{"status": "ok", "result": {"ok": 1}}
```

### Schema Discovery

List databases visible to the configured MySQL user:

```text
show_databases()
```

List tables from the configured default database:

```text
list_tables()
```

List tables from an explicit database:

```text
list_tables(database="analytics")
```

Describe a table from the default database:

```text
describe_table(table_name="users")
```

Describe a table from an explicit database:

```text
describe_table(table_name="orders", database="commerce")
```

### Read Queries

Simple read query:

```sql
SELECT id, email
FROM users
WHERE status = %s
LIMIT 10
```

Parameters for the query:

```json
["active"]
```

Call as:

```text
sql_query(
  query="SELECT id, email FROM users WHERE status = %s LIMIT 10",
  params_json="[\"active\"]"
)
```

Request more rows when needed:

```text
sql_query(
  query="SELECT id, created_at FROM audit_events ORDER BY created_at DESC",
  max_rows=1000
)
```

Use qualified table names for multi-database reads when the MySQL user has grants:

```sql
SELECT u.id, a.account_name
FROM app_db.users AS u
JOIN billing_db.accounts AS a ON a.user_id = u.id
LIMIT 25
```

Allowed metadata examples:

```sql
SHOW TABLES;
SHOW CREATE TABLE users;
DESCRIBE users;
EXPLAIN SELECT * FROM users WHERE id = %s;
```

Rejected examples:

```sql
WITH recent AS (SELECT * FROM users) SELECT * FROM recent;
UPDATE users SET active = 0 WHERE id = %s;
DELETE FROM users WHERE id = %s;
```

### Writes

`sql_execute` is disabled by default. If it raises this error, the server is behaving correctly:

```text
Writes are disabled. Set MYSQL_MCP_ALLOW_WRITES=true to enable.
```

Before any write, the agent must:

1. Confirm the exact database and table.
2. Preview target rows with `sql_query`.
3. Get explicit user confirmation of the write.
4. Ensure `MYSQL_MCP_ALLOW_WRITES=true`.
5. Prefer a least-privilege MySQL user for the intended write scope.

Example preview:

```sql
SELECT id, status
FROM users
WHERE id = %s;
```

Example confirmed write:

```text
sql_execute(
  query="UPDATE users SET status = %s WHERE id = %s",
  params_json="[\"inactive\", 123]"
)
```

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
