from __future__ import annotations

import os
import ssl
from dataclasses import dataclass
from pathlib import Path


def _env(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name)
    if value is None or value == "":
        return default
    return value


def _bool_env(name: str, default: bool) -> bool:
    value = _env(name)
    if value is None:
        return default
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "y", "on"}:
        return True
    if normalized in {"0", "false", "no", "n", "off"}:
        return False
    raise ValueError(f"{name} must be a boolean value, got {value!r}")


def _int_env(name: str, default: int) -> int:
    value = _env(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer, got {value!r}") from exc


def _path_env(name: str) -> Path | None:
    value = _env(name)
    return Path(value).expanduser() if value else None


@dataclass(frozen=True)
class MySQLConfig:
    host: str
    port: int
    user: str
    password: str
    database: str | None
    ssl_enabled: bool
    ssl_verify: bool
    ssl_ca_cert: Path | None
    ssl_capath: Path | None
    ssl_client_cert: Path | None
    ssl_client_key: Path | None
    allow_writes: bool
    max_rows: int
    connect_timeout: int
    query_timeout: int

    @classmethod
    def from_env(cls) -> MySQLConfig:
        user = _env("MYSQL_MCP_USER")
        # Read the password directly so an explicitly set empty string is
        # allowed for local accounts with no password.
        password = os.getenv("MYSQL_MCP_PASSWORD")
        if not user:
            raise ValueError("MYSQL_MCP_USER is required")
        if password is None:
            raise ValueError("MYSQL_MCP_PASSWORD is required")

        config = cls(
            host=_env("MYSQL_MCP_HOST", "127.0.0.1") or "127.0.0.1",
            port=_int_env("MYSQL_MCP_PORT", 3306),
            user=user,
            password=password,
            database=_env("MYSQL_MCP_DATABASE"),
            ssl_enabled=_bool_env("MYSQL_MCP_SSL", False),
            ssl_verify=_bool_env("MYSQL_MCP_SSL_VERIFY", True),
            ssl_ca_cert=_path_env("MYSQL_MCP_SSL_CA_CERT"),
            ssl_capath=_path_env("MYSQL_MCP_SSL_CAPATH"),
            ssl_client_cert=_path_env("MYSQL_MCP_SSL_CLIENT_CERT"),
            ssl_client_key=_path_env("MYSQL_MCP_SSL_CLIENT_KEY"),
            allow_writes=_bool_env("MYSQL_MCP_ALLOW_WRITES", False),
            max_rows=_int_env("MYSQL_MCP_MAX_ROWS", 200),
            connect_timeout=_int_env("MYSQL_MCP_CONNECT_TIMEOUT", 10),
            query_timeout=_int_env("MYSQL_MCP_QUERY_TIMEOUT", 30),
        )
        config.validate()
        return config

    def validate(self) -> None:
        if self.port < 1 or self.port > 65535:
            raise ValueError("MYSQL_MCP_PORT must be between 1 and 65535")
        if self.max_rows < 1:
            raise ValueError("MYSQL_MCP_MAX_ROWS must be at least 1")
        if self.connect_timeout < 1:
            raise ValueError("MYSQL_MCP_CONNECT_TIMEOUT must be at least 1")
        if self.query_timeout < 1:
            raise ValueError("MYSQL_MCP_QUERY_TIMEOUT must be at least 1")
        if self.ssl_client_key and not self.ssl_client_cert:
            raise ValueError("MYSQL_MCP_SSL_CLIENT_CERT is required with MYSQL_MCP_SSL_CLIENT_KEY")
        for path in [
            self.ssl_ca_cert,
            self.ssl_capath,
            self.ssl_client_cert,
            self.ssl_client_key,
        ]:
            if path and not path.exists():
                raise ValueError(f"Configured TLS path does not exist: {path}")

    def ssl_context(self) -> ssl.SSLContext | None:
        if not self.ssl_enabled:
            return None

        if self.ssl_verify:
            context = ssl.create_default_context(cafile=self._as_str(self.ssl_ca_cert))
            if self.ssl_capath:
                context.load_verify_locations(capath=str(self.ssl_capath))
            context.check_hostname = True
            context.verify_mode = ssl.CERT_REQUIRED
        else:
            context = ssl._create_unverified_context()

        if self.ssl_client_cert:
            context.load_cert_chain(
                certfile=str(self.ssl_client_cert),
                keyfile=self._as_str(self.ssl_client_key),
            )

        return context

    def sanitized(self) -> dict[str, object]:
        return {
            "host": self.host,
            "port": self.port,
            "user": self.user,
            "database": self.database,
            "password_set": bool(self.password),
            "ssl_enabled": self.ssl_enabled,
            "ssl_verify": self.ssl_verify,
            "ssl_ca_cert_set": self.ssl_ca_cert is not None,
            "ssl_capath_set": self.ssl_capath is not None,
            "ssl_client_cert_set": self.ssl_client_cert is not None,
            "ssl_client_key_set": self.ssl_client_key is not None,
            "allow_writes": self.allow_writes,
            "max_rows": self.max_rows,
            "connect_timeout": self.connect_timeout,
            "query_timeout": self.query_timeout,
        }

    @staticmethod
    def _as_str(path: Path | None) -> str | None:
        return str(path) if path else None
