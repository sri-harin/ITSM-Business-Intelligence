"""
config.py - application settings.

Every setting comes from an ENVIRONMENT VARIABLE (or from a local `.env` file in the project root, which is
never committed to Git). There is deliberately NO default password: if DB_PASSWORD is missing the app refuses to
start and tells you what to do.
"""
from __future__ import annotations

import logging
import os
import secrets
from dataclasses import dataclass
from pathlib import Path

try:  # python-dotenv is optional: without it, real environment variables still work
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    load_dotenv = None

log = logging.getLogger(__name__)
PROJECT_ROOT = Path(__file__).resolve().parents[1]


class ConfigError(RuntimeError):
    """Raised when a required setting is missing or has an invalid value."""


@dataclass(frozen=True)
class Settings:
    db_host: str = "localhost"
    db_port: int = 3306
    db_user: str = "root"
    db_password: str = ""
    db_name: str = "itsm_db"
    secret_key: str = ""              # signs the session cookie (flash messages + CSRF token)
    debug: bool = False               # NEVER enable on a shared or public server
    host: str = "127.0.0.1"           # only this computer can reach the app
    port: int = 5000
    connect_timeout: int = 5          # seconds to wait for MySQL before giving up
    duplicate_window_minutes: int = 5  # identical tickets inside this window are rejected


def _as_bool(value: str) -> bool:
    return str(value).strip().lower() in {"1", "true", "yes", "on"}


def _as_int(environ, name: str, default: int, minimum: int = 1) -> int:
    raw = environ.get(name, "").strip()
    if not raw:
        return default
    try:
        number = int(raw)
    except ValueError:
        raise ConfigError(f"{name} must be a whole number, got {raw!r}.") from None
    if number < minimum:
        raise ConfigError(f"{name} must be at least {minimum}, got {number}.")
    return number


def load_settings(environ=None) -> Settings:
    """Build Settings from environment variables. Pass a dict as `environ` in tests."""
    if environ is None:
        if load_dotenv is not None:
            load_dotenv(PROJECT_ROOT / ".env", override=False)  # real environment variables win over .env
        environ = os.environ

    if "DB_PASSWORD" not in environ:
        raise ConfigError(
            "DB_PASSWORD is not set. Copy .env.example to .env in the project root and put your MySQL "
            "password there (or set the DB_PASSWORD environment variable)."
        )

    secret_key = environ.get("SECRET_KEY", "").strip()
    if not secret_key:
        secret_key = secrets.token_hex(32)
        log.warning("SECRET_KEY is not set: using a random key for this run (open forms are invalidated on restart).")

    return Settings(
        db_host=environ.get("DB_HOST", "localhost").strip() or "localhost",
        db_port=_as_int(environ, "DB_PORT", 3306),
        db_user=environ.get("DB_USER", "root").strip() or "root",
        db_password=environ["DB_PASSWORD"],
        db_name=environ.get("DB_NAME", "itsm_db").strip() or "itsm_db",
        secret_key=secret_key,
        debug=_as_bool(environ.get("FLASK_DEBUG", "0")),
        host=environ.get("FLASK_HOST", "127.0.0.1").strip() or "127.0.0.1",
        port=_as_int(environ, "FLASK_PORT", 5000),
        connect_timeout=_as_int(environ, "DB_CONNECT_TIMEOUT", 5),
        duplicate_window_minutes=_as_int(environ, "DUPLICATE_WINDOW_MINUTES", 5, minimum=0),
    )
