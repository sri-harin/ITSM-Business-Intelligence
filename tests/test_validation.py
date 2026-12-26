"""Unit tests for validation.py and config.py - no database needed."""
import re
from pathlib import Path

import pytest

import conftest  # noqa: F401  (puts app/ on the import path)
from config import ConfigError, load_settings
from validation import (parse_id, validate_status, validate_ticket_form)

APP_DIR = Path(__file__).resolve().parents[1] / "app"
GOOD = dict(employee_id="1", technician_id="2", category_id="3", priority="High",
            subject="VPN not connecting", description="Cannot connect from home")


def test_valid_form_passes_and_is_cleaned():
    clean, errors = validate_ticket_form(dict(GOOD, subject="  VPN    not   connecting  "))
    assert errors == []
    assert clean["subject"] == "VPN not connecting" and clean["employee_id"] == 1


@pytest.mark.parametrize("field,value", [
    ("subject", ""), ("subject", "     "), ("subject", "ab"), ("subject", "x" * 201),
    ("description", ""), ("description", "   "), ("description", "abc"), ("description", "y" * 2001),
    ("subject", "bad\x00subject"), ("subject", "two\nlines"),
    ("priority", "Urgent"), ("priority", ""), ("priority", "critical"),
    ("employee_id", ""), ("employee_id", "abc"), ("employee_id", "0"), ("employee_id", "-5"),
    ("employee_id", "1 OR 1=1"), ("employee_id", "99999999999"), ("employee_id", "٣"),
    ("technician_id", "1.5"), ("category_id", "1; DROP TABLE tickets"),
])
def test_bad_values_are_rejected(field, value):
    _, errors = validate_ticket_form(dict(GOOD, **{field: value}))
    assert errors, f"{field}={value!r} should have been rejected"


def test_missing_fields_are_rejected():
    _, errors = validate_ticket_form({})
    assert len(errors) == 6


def test_description_may_have_line_breaks():
    _, errors = validate_ticket_form(dict(GOOD, description="line one\nline two"))
    assert errors == []


@pytest.mark.parametrize("status", ["Open", "Pending", "In Progress", "Resolved", "Closed"])
def test_known_statuses_accepted(status):
    assert validate_status(status) == (status, None)


@pytest.mark.parametrize("status", ["", None, "resolved", "Done", "Resolved'; DROP TABLE tickets;--"])
def test_unknown_statuses_rejected(status):
    assert validate_status(status)[1] is not None


def test_parse_id_limits():
    assert parse_id("2147483647", "x")[0] == 2147483647
    assert parse_id("2147483648", "x")[0] is None


# ---------------------------------------------------------------- configuration / credentials
def test_app_refuses_to_start_without_a_password():
    with pytest.raises(ConfigError, match="DB_PASSWORD"):
        load_settings({})


def test_settings_come_from_environment():
    s = load_settings({"DB_PASSWORD": "pw", "DB_USER": "itsm_app", "DB_HOST": "db.local", "DB_PORT": "3307",
                       "DB_NAME": "x", "SECRET_KEY": "abc"})
    assert (s.db_password, s.db_user, s.db_host, s.db_port, s.db_name, s.secret_key) == \
           ("pw", "itsm_app", "db.local", 3307, "x", "abc")


def test_empty_password_is_allowed_when_explicitly_set():
    assert load_settings({"DB_PASSWORD": ""}).db_password == ""


def test_debug_is_off_by_default_and_only_on_when_asked():
    assert load_settings({"DB_PASSWORD": "x"}).debug is False
    assert load_settings({"DB_PASSWORD": "x", "FLASK_DEBUG": "0"}).debug is False
    assert load_settings({"DB_PASSWORD": "x", "FLASK_DEBUG": "1"}).debug is True


def test_invalid_port_is_reported_clearly():
    with pytest.raises(ConfigError, match="DB_PORT"):
        load_settings({"DB_PASSWORD": "x", "DB_PORT": "abc"})


def test_no_password_literal_in_source_code():
    pattern = re.compile(r"""password\s*=\s*["'][^"']+["']""", re.IGNORECASE)
    for path in APP_DIR.glob("*.py"):
        for number, line in enumerate(path.read_text().splitlines(), 1):
            assert not pattern.search(line), f"hard-coded password in {path.name}:{number}"


def test_debug_is_not_hard_coded_on():
    for path in APP_DIR.glob("*.py"):
        assert "debug=True" not in path.read_text().replace(" ", ""), path.name
