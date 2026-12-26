"""
db.py - opens MySQL connections and turns connection problems into one clear exception.

The rest of the app never sees raw mysql.connector connection errors (which can contain server details);
it only sees DatabaseUnavailable, and the details go to the log.
"""
from __future__ import annotations

import logging
from contextlib import contextmanager

import mysql.connector

log = logging.getLogger(__name__)


class DatabaseUnavailable(Exception):
    """MySQL could not be reached or refused the login."""


def connect(settings):
    try:
        return mysql.connector.connect(
            host=settings.db_host,
            port=settings.db_port,
            user=settings.db_user,
            password=settings.db_password,
            database=settings.db_name,
            connection_timeout=settings.connect_timeout,
        )
    except mysql.connector.Error as exc:
        # Log the technical reason (error number + message). The password is never part of it.
        log.error("Could not connect to MySQL at %s:%s (db=%s, user=%s): %s",
                  settings.db_host, settings.db_port, settings.db_name, settings.db_user, exc)
        raise DatabaseUnavailable("The database is not reachable.") from exc


@contextmanager
def session(settings):
    """`with session(settings) as conn:` - always closes the connection; rolls back if something fails."""
    conn = connect(settings)
    try:
        yield conn
    except Exception:
        try:
            conn.rollback()
        except mysql.connector.Error:  # the connection may already be broken
            pass
        raise
    finally:
        try:
            conn.close()
        except mysql.connector.Error:
            pass
