# Skills

This repo includes a standalone Codex skill package and a reusable MySQL MCP server. Use this file as the shortest install path for another AI agent.

## Install The Skill For Codex

The skill package lives at:

```text
packages/mysql-mcp-codex-skill/
```

Copy that folder into a Codex skills directory and name the destination `mysql-mcp`.

Windows example:

```text
C:\Users\YOUR_USER\.codex\skills\mysql-mcp
```

macOS/Linux example:

```text
~/.codex/skills/mysql-mcp
```

After copying the skill, restart Codex so the new skill metadata is loaded.

## Install The MCP Server For Codex

1. Clone this repo.
2. Create a Python 3.11+ virtual environment inside the repo.
3. Install the package into that virtual environment.
4. Add the MCP server to Codex config using the virtual environment's Python executable.
5. Store secrets outside Git.
6. Restart Codex.

Windows PowerShell:

```powershell
git clone git@github.com:YOUR_ORG/mysql-mcp-server.git
cd mysql-mcp-server

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Codex config example on Windows:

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

Keep `MYSQL_MCP_PASSWORD` in an inherited environment variable or local secret manager, not in this repo and not in committed config.

## SSL And PEM Rules

Default:

```text
MYSQL_MCP_SSL=false
```

This default is only for localhost, local tunnels, or managed local proxies. For direct remote MySQL, use:

```text
MYSQL_MCP_SSL=true
MYSQL_MCP_SSL_VERIFY=true
MYSQL_MCP_SSL_CA_CERT=C:\Users\YOUR_USER\.mysql-certs\ca.pem
```

Recommended PEM locations:

```text
C:\Users\YOUR_USER\.mysql-certs\ca.pem
C:\Users\YOUR_USER\.mysql-certs\client-cert.pem
C:\Users\YOUR_USER\.mysql-certs\client-key.pem
~/.mysql-certs/ca.pem
~/.mysql-certs/client-cert.pem
~/.mysql-certs/client-key.pem
```

Never commit `.env`, PEM, key, certificate, or credential files.

## How To Use The MCP

After Codex restarts and loads the server, use tools in this order:

1. `get_connection_info`: confirm host, database, SSL status, `password_set`, and write lock status.
2. `ping_db`: verify the MySQL connection.
3. `show_databases`: list databases visible to the configured user.
4. `list_tables`: inspect tables in the selected database.
5. `describe_table`: inspect columns before writing SQL.
6. `sql_query`: run read-only SQL with `%s` placeholders and JSON parameters.
7. `sql_execute`: run writes only when `MYSQL_MCP_ALLOW_WRITES=true` and the user has explicitly confirmed the database, tables, and target rows.

Example read query:

```sql
SELECT id, email
FROM users
WHERE status = %s
LIMIT 10
```

Example `params_json`:

```json
["active"]
```

The skill tells another AI agent the same workflow in a compact, triggerable form: installation, Codex config, SSL choices, PEM placement, library choices, and SQL safety rules.
