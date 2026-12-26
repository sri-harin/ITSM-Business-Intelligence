"""
Shared test set-up.

The integration tests need a MySQL/MariaDB server. They build a SEPARATE scratch database (default name
`itsm_test`) from sql/01_create_schema.sql and the CSV files, so your real `itsm_db` is never touched.

Connection settings come from the same environment variables as the app (DB_HOST, DB_PORT, DB_USER, DB_PASSWORD).
If the server cannot be reached the integration tests are SKIPPED (not failed).
"""
import csv
import os
import re
import sys
from pathlib import Path

import mysql.connector
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

from app import create_app  # noqa: E402  (app/app.py)
from config import Settings  # noqa: E402

TEST_DB = os.getenv("TEST_DB_NAME", "itsm_test")
TABLE_FILES = ["departments", "employees", "technicians", "categories", "sla", "tickets"]


def admin_params(database=None):
    params = dict(host=os.getenv("DB_HOST", "localhost"), port=int(os.getenv("DB_PORT", "3306")),
                  user=os.getenv("DB_USER", "root"), password=os.environ["DB_PASSWORD"], connection_timeout=5)
    if database:
        params["database"] = database
    return params


def load_csv(conn, table):
    with open(ROOT / "database" / f"{table}.csv", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = [[None if v in ("NULL", "") else v for v in row] for row in reader]
    sql = f"INSERT INTO {table} ({', '.join(header)}) VALUES ({', '.join(['%s'] * len(header))})"
    cur = conn.cursor()
    cur.executemany(sql, rows)
    conn.commit()
    cur.close()


@pytest.fixture(scope="session")
def test_database():
    """Create the scratch database once per test run."""
    if "DB_PASSWORD" not in os.environ:
        pytest.skip("DB_PASSWORD is not set - integration tests skipped")
    assert "test" in TEST_DB.lower() and TEST_DB != os.getenv("DB_NAME", "itsm_db"), \
        "refusing to use a database that is not clearly a test database"
    try:
        conn = mysql.connector.connect(**admin_params())
    except mysql.connector.Error as exc:
        pytest.skip(f"MySQL not reachable - integration tests skipped ({exc})")
    cur = conn.cursor()
    cur.execute(f"DROP DATABASE IF EXISTS {TEST_DB}")
    ddl = (ROOT / "sql" / "01_create_schema.sql").read_text().replace("itsm_db", TEST_DB)
    ddl = "\n".join(line for line in ddl.splitlines() if not line.strip().startswith("--"))
    for statement in filter(None, (s.strip() for s in ddl.split(";"))):
        cur.execute(statement)
    conn.database = TEST_DB
    for table in TABLE_FILES:
        load_csv(conn, table)
    cur.close()
    conn.close()
    yield TEST_DB
    conn = mysql.connector.connect(**admin_params())
    conn.cursor().execute(f"DROP DATABASE IF EXISTS {TEST_DB}")
    conn.close()


@pytest.fixture()
def fresh_data(test_database):
    """Put the 500 seeded tickets back before every test."""
    conn = mysql.connector.connect(**admin_params(test_database))
    cur = conn.cursor()
    cur.execute("DELETE FROM tickets")
    cur.execute("ALTER TABLE tickets AUTO_INCREMENT = 1")
    conn.commit()
    load_csv(conn, "tickets")
    cur.close()
    conn.close()


def make_settings(db_name, **overrides):
    base = dict(db_host=os.getenv("DB_HOST", "localhost"), db_port=int(os.getenv("DB_PORT", "3306")),
                db_user=os.getenv("DB_USER", "root"), db_password=os.environ.get("DB_PASSWORD", ""),
                db_name=db_name, secret_key="test-secret", connect_timeout=2)
    base.update(overrides)
    return Settings(**base)


@pytest.fixture()
def app(test_database, fresh_data):
    return create_app(make_settings(test_database))


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def db_query(test_database):
    """db_query("SELECT ...", params) -> list of dict rows, using a brand-new connection each time."""
    def run(sql, params=()):
        conn = mysql.connector.connect(**admin_params(test_database))
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        rows = cur.fetchall() if cur.with_rows else []
        conn.commit()
        cur.close()
        conn.close()
        return rows
    return run


def csrf_for(client):
    """Open the dashboard once (this creates the session token) and return the token."""
    client.get("/")
    with client.session_transaction() as s:
        return s["csrf_token"]


VALID_TICKET = dict(employee_id="1", technician_id="1", category_id="1", priority="Medium",
                    subject="Laptop will not boot", description="Black screen after the logo appears")


def post_ticket(client, token=None, **overrides):
    data = dict(VALID_TICKET, **overrides)
    data["csrf_token"] = token if token is not None else csrf_for(client)
    return client.post("/add_ticket", data=data)


def post_status(client, ticket_id, status, token=None):
    token = token if token is not None else csrf_for(client)
    return client.post(f"/update_status/{ticket_id}", data={"status": status, "csrf_token": token})
