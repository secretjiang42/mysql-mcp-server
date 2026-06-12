# Security Policy

## Scope

This project is a local Model Context Protocol server that lets MCP clients and
AI agents inspect or query MySQL databases. Treat it as security-sensitive
infrastructure: a misconfigured server, overly privileged database user, or
unsafe agent workflow can expose secrets, leak data, or modify/delete records.

## Supported Versions

Security fixes are handled on the `main` branch until this project publishes
versioned releases. If releases are introduced later, this policy should be
updated with the supported version range.

## Reporting a Vulnerability

Use GitHub's private vulnerability reporting or security advisory flow when it
is available for this repository. If that is not available, contact the
maintainer through GitHub and request a private channel before sharing exploit
details, credentials, database names, hostnames, customer data, logs, dumps, or
other sensitive information.

Please include:

- A short description of the issue and impact.
- Affected version, commit, or branch.
- Minimal reproduction steps that do not include real secrets or production
  data.
- Whether the issue can cause credential exposure, unauthorized reads,
  database writes, schema changes, or data loss.

## Operational Warnings

- Do not expose this MCP server directly to the internet.
- Do not commit `.env` files, passwords, tokens, private keys, TLS client keys,
  database dumps, or customer data.
- Use a dedicated MySQL account with the least privileges needed for the task.
  Prefer a read-only account for normal AI-assisted exploration.
- Keep `MYSQL_MCP_ALLOW_WRITES=false` unless you intentionally need writes.
- Before enabling writes, make a backup, verify restore procedures, preview the
  exact target rows, and require explicit human confirmation for each
  destructive or schema-changing operation.
- Prefer TLS with certificate verification for direct network connections. A
  local tunnel or proxy may terminate TLS separately, but plain remote database
  connections can expose credentials and query results.
- Limit result sizes with `MYSQL_MCP_MAX_ROWS` and avoid sending sensitive or
  unnecessary data to AI models.

## Security Reviews and Automated Checks

This project uses automated checks, but they are not a substitute for a formal
security audit or penetration test.

- GitHub CodeQL was enabled through GitHub and passed on the PR that introduced
  this security policy.
- `pip-audit 2.10.0` was run locally against the project virtual environment on
  2026-06-12 and reported: "No known vulnerabilities found."
- GitHub Actions runs `pip-audit` on pull requests, pushes to `main`, weekly
  schedule, and manual dispatch.
- GitHub Actions runs OSV-Scanner on pull requests and as a weekly/push scan.
  OSV results are uploaded to GitHub code scanning when findings are produced.
- No independent third-party security audit or penetration test has been
  performed unless one is explicitly documented in a later release note.

## AI Model and Agent Risks

AI models and autonomous agents can misunderstand instructions, hallucinate SQL,
reuse stale context, call tools in the wrong order, or operate on the wrong
database. This server includes fail-closed defaults for writes, but those
defaults do not replace human review.

When using this server with an AI model:

- Assume generated SQL may be wrong until reviewed.
- Confirm the database, table, filters, and expected row count before any write.
- Prefer transactions and rollbacks for test writes where supported.
- Never rely on an AI model as the only approval layer for irreversible changes.
- Keep production credentials separate from development and test credentials.

## Data Loss Disclaimer

This software can be configured to execute mutating SQL. Incorrect queries,
incorrect connection settings, unsafe prompts, model/tooling errors, or operator
mistakes can cause permanent data loss or service disruption. You are
responsible for access control, backups, restores, audit logging, and human
approval processes around any database connected to this server.
