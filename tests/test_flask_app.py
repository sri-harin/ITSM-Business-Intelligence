"""
Integration tests for the Flask app (they talk to a real MySQL/MariaDB scratch database, see conftest.py).
Grouped by the Step 2 improvement they prove.
"""
import re
import threading

import pytest

import repository
from app import create_app
from conftest import (VALID_TICKET, csrf_for, make_settings, post_status, post_ticket)


# ============================================================ existing features still work
def test_dashboard_loads_with_the_verified_kpis(client):
    html = client.get("/").get_data(as_text=True)
    values = re.findall(r'<div class="value">(.*?)</div>', html)
    assert values == ["500", "200", "300", "40.00%", "4.00/5", "125"]


def test_recent_tickets_table_shows_latest_15_newest_first(client):
    html = client.get("/").get_data(as_text=True)
    ids = [int(i) for i in re.findall(r"<strong>#(\d+)</strong>", html)]
    assert ids == list(range(500, 485, -1))


def test_priority_badges_are_rendered(client):
    html = client.get("/").get_data(as_text=True)
    assert "badge-critical" in html or "badge-high" in html or "badge-medium" in html or "badge-low" in html


@pytest.mark.parametrize("priority,sla_id,hours", [("Critical", 1, 4), ("High", 2, 8), ("Medium", 3, 24), ("Low", 4, 48)])
def test_new_ticket_gets_the_sla_of_its_priority(client, db_query, priority, sla_id, hours):
    response = post_ticket(client, priority=priority, subject=f"SLA check {priority}")
    assert response.status_code == 302
    row = db_query("SELECT t.sla_id, t.status, t.resolved_at, t.satisfaction_rating, s.resolution_hours "
                   "FROM tickets t JOIN sla s ON s.sla_id=t.sla_id WHERE t.ticket_id=501")[0]
    assert (row["sla_id"], row["status"], row["resolution_hours"]) == (sla_id, "Open", hours)
    assert row["resolved_at"] is None and row["satisfaction_rating"] is None


def test_success_message_is_shown_after_creating_a_ticket(client):
    response = post_ticket(client)
    page = client.get(response.headers["Location"]).get_data(as_text=True)
    assert "Ticket #501 created" in page and "SLA target 24 hours" in page


def test_new_ticket_appears_in_recent_tickets_and_kpis(client):
    post_ticket(client, subject="Printer jam on floor 2")
    html = client.get("/").get_data(as_text=True)
    assert "Printer jam on floor 2" in html and "<strong>#501</strong>" in html
    assert re.findall(r'<div class="value">(.*?)</div>', html)[:3] == ["501", "200", "301"]


def test_status_update_to_resolved_saves_resolved_at(client, db_query):
    assert post_status(client, 1, "Resolved").status_code == 302     # ticket 1 starts In Progress
    row = db_query("SELECT status, resolved_at FROM tickets WHERE ticket_id=1")[0]
    assert row["status"] == "Resolved" and row["resolved_at"] is not None


# ============================================================ 3. input validation (server side)
BAD_FORMS = [
    dict(subject=""), dict(subject="   "), dict(subject="ab"), dict(subject="x" * 201),
    dict(description=""), dict(description="  "), dict(description="y" * 2001),
    dict(priority="Urgent"), dict(priority=""),
    dict(employee_id="abc"), dict(employee_id="0"), dict(employee_id="1 OR 1=1"),
    dict(employee_id="9999"), dict(technician_id="9999"), dict(category_id="9999"),
    dict(subject="tab\x00null"),
]


@pytest.mark.parametrize("override", BAD_FORMS, ids=[str(sorted(o.items())[0])[:40] for o in BAD_FORMS])
def test_invalid_ticket_is_rejected_and_nothing_is_saved(client, db_query, override):
    response = post_ticket(client, **override)
    assert response.status_code == 400
    assert db_query("SELECT COUNT(*) AS n FROM tickets")[0]["n"] == 500


def test_empty_form_and_missing_fields_are_rejected(client, db_query):
    token = csrf_for(client)
    assert client.post("/add_ticket", data={"csrf_token": token}).status_code == 400
    assert db_query("SELECT COUNT(*) AS n FROM tickets")[0]["n"] == 500


def test_invalid_form_keeps_what_the_user_typed_and_reopens_the_form(client):
    response = post_ticket(client, subject="Keep this subject", description="no", priority="High", category_id="3")
    html = response.get_data(as_text=True)
    assert response.status_code == 400
    assert 'value="Keep this subject"' in html and 'style="display: block;"' in html
    assert re.search(r'<option value="High" selected>', html) and re.search(r'<option value="3" selected>', html)
    assert "Description must be at least 5 characters" in html


@pytest.mark.parametrize("bad_status", ["", "Done", "resolved", "Resolved'; DROP TABLE tickets;--"])
def test_invalid_status_is_rejected_and_ticket_unchanged(client, db_query, bad_status):
    response = post_status(client, 1, bad_status)
    assert response.status_code == 400
    assert db_query("SELECT status FROM tickets WHERE ticket_id=1")[0]["status"] == "In Progress"


def test_status_update_for_a_ticket_that_does_not_exist(client):
    response = post_status(client, 9999, "Resolved")
    assert response.status_code == 404
    assert "Ticket #9999 does not exist" in response.get_data(as_text=True)


def test_missing_csrf_token_is_rejected(client, db_query):
    assert client.post("/add_ticket", data=VALID_TICKET).status_code == 400
    assert client.post("/update_status/1", data={"status": "Resolved"}).status_code == 400
    assert client.post("/update_status/1", data={"status": "Resolved", "csrf_token": "wrong"}).status_code == 400
    assert db_query("SELECT status FROM tickets WHERE ticket_id=1")[0]["status"] == "In Progress"
    assert db_query("SELECT COUNT(*) AS n FROM tickets")[0]["n"] == 500


def test_oversized_request_is_rejected(client):
    response = client.post("/add_ticket", data={"csrf_token": csrf_for(client), "description": "z" * 70000})
    assert response.status_code == 413


# ============================================================ 4. SQL injection / XSS
def test_sql_injection_text_is_stored_as_plain_text_and_tables_survive(client, db_query):
    evil = "x'); DROP TABLE tickets; --"
    assert post_ticket(client, subject=evil, description="'; DELETE FROM tickets; --").status_code == 302
    rows = db_query("SELECT subject, description FROM tickets WHERE ticket_id=501")
    assert rows[0]["subject"] == evil and rows[0]["description"] == "'; DELETE FROM tickets; --"
    assert db_query("SELECT COUNT(*) AS n FROM tickets")[0]["n"] == 501


def test_html_in_a_subject_is_escaped_on_the_page(client):
    post_ticket(client, subject="<script>alert(1)</script>")
    html = client.get("/").get_data(as_text=True)
    assert "<script>alert(1)</script>" not in html and "&lt;script&gt;alert(1)&lt;/script&gt;" in html


def test_all_sql_in_the_repository_uses_parameters_not_string_building():
    source = open(repository.__file__).read()
    assert not re.search(r"""execute\(\s*f["']""", source), "f-string SQL found"
    assert not re.search(r"""execute\([^)]*["']\s*%\s*\(""", source), "% formatting SQL found"
    assert ".format(" not in source


# ============================================================ 5. database connection errors
@pytest.mark.parametrize("override", [dict(db_port=1), dict(db_password="definitely-wrong-password")],
                         ids=["server not reachable", "wrong password"])
def test_database_failure_shows_a_friendly_page(test_database, override):
    broken = create_app(make_settings(test_database, **override)).test_client()
    with broken.session_transaction() as s:
        s["csrf_token"] = "abc"
    for response in (broken.get("/"),
                     broken.post("/add_ticket", data=dict(VALID_TICKET, csrf_token="abc")),
                     broken.post("/update_status/1", data={"status": "Resolved", "csrf_token": "abc"})):
        text = response.get_data(as_text=True)
        assert response.status_code == 503 and "Database unavailable" in text
        assert "Traceback" not in text and "definitely-wrong-password" not in text and "mysql.connector" not in text


def test_unexpected_server_error_shows_no_stack_trace(app, client, monkeypatch):
    def boom(cur):
        raise RuntimeError("secret internal detail")
    monkeypatch.setattr(repository, "dashboard_data", boom)
    response = client.get("/")
    text = response.get_data(as_text=True)
    assert response.status_code == 500 and "Traceback" not in text and "secret internal detail" not in text


def test_debug_mode_is_off_in_the_app(app):
    assert app.debug is False


# ============================================================ 6. duplicate submissions
def test_same_ticket_twice_creates_only_one(client, db_query):
    first, second = post_ticket(client), post_ticket(client)
    assert (first.status_code, second.status_code) == (302, 409)
    assert "duplicate" in second.get_data(as_text=True).lower()
    assert db_query("SELECT COUNT(*) AS n FROM tickets")[0]["n"] == 501


def test_duplicate_check_ignores_capital_letters_and_extra_spaces(client):
    post_ticket(client, subject="Email not syncing")
    assert post_ticket(client, subject="  EMAIL   not syncing ").status_code == 409


def test_a_different_subject_employee_category_or_priority_is_not_a_duplicate(client):
    post_ticket(client, subject="Monitor flickers")
    for change in (dict(subject="Monitor flickers badly"), dict(employee_id="2"), dict(category_id="2"), dict(priority="High")):
        assert post_ticket(client, **dict(dict(subject="Monitor flickers"), **change)).status_code == 302, change


def test_same_ticket_is_allowed_again_after_the_time_window(client, db_query):
    post_ticket(client, subject="Wi-Fi drops")
    db_query("UPDATE tickets SET created_at = created_at - INTERVAL 10 MINUTE WHERE ticket_id=501")
    assert post_ticket(client, subject="Wi-Fi drops").status_code == 302


def test_duplicate_check_can_be_switched_off(test_database, fresh_data):
    c = create_app(make_settings(test_database, duplicate_window_minutes=0)).test_client()
    assert (post_ticket(c).status_code, post_ticket(c).status_code) == (302, 302)


def test_eight_simultaneous_identical_submissions_create_exactly_one_ticket(app, db_query):
    results, clients = [], [app.test_client() for _ in range(8)]
    tokens = [csrf_for(c) for c in clients]
    barrier = threading.Barrier(8)

    def submit(c, token):
        barrier.wait()
        results.append(post_ticket(c, token=token, subject="Simultaneous double click").status_code)

    threads = [threading.Thread(target=submit, args=(c, t)) for c, t in zip(clients, tokens)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert sorted(results) == [302] + [409] * 7
    assert db_query("SELECT COUNT(*) AS n FROM tickets WHERE subject='Simultaneous double click'")[0]["n"] == 1


# ============================================================ 8. resolved_at when re-opened
def test_reopening_a_resolved_ticket_clears_resolved_at(client, db_query):
    before = db_query("SELECT status, resolved_at FROM tickets WHERE ticket_id=3")[0]       # seeded: Resolved
    assert before["status"] == "Resolved" and before["resolved_at"] is not None
    for reopened_status in ("Open", "Pending", "In Progress"):
        post_status(client, 3, "Resolved")
        assert db_query("SELECT resolved_at FROM tickets WHERE ticket_id=3")[0]["resolved_at"] is not None
        response = post_status(client, 3, reopened_status)
        row = db_query("SELECT status, resolved_at FROM tickets WHERE ticket_id=3")[0]
        assert (row["status"], row["resolved_at"]) == (reopened_status, None)
    assert "re-opened" in client.get(response.headers["Location"]).get_data(as_text=True)


def test_resolved_to_closed_keeps_the_original_resolved_time(client, db_query):
    original = db_query("SELECT resolved_at FROM tickets WHERE ticket_id=3")[0]["resolved_at"]
    post_status(client, 3, "Closed")
    row = db_query("SELECT status, resolved_at FROM tickets WHERE ticket_id=3")[0]
    assert row["status"] == "Closed" and row["resolved_at"] == original


def test_resolving_again_after_reopening_sets_a_new_resolved_time(client, db_query):
    post_status(client, 3, "Open")
    post_status(client, 3, "Resolved")
    row = db_query("SELECT resolved_at, created_at FROM tickets WHERE ticket_id=3")[0]
    assert row["resolved_at"] is not None and row["resolved_at"] >= row["created_at"]


def test_setting_the_same_status_changes_nothing(client, db_query):
    before = db_query("SELECT status, resolved_at FROM tickets WHERE ticket_id=3")[0]
    response = post_status(client, 3, "Resolved")
    assert db_query("SELECT status, resolved_at FROM tickets WHERE ticket_id=3")[0] == before
    assert "already Resolved" in client.get(response.headers["Location"]).get_data(as_text=True)


# ============================================================ 9. employee dropdown
def test_dropdown_lists_all_100_employees(client):
    html = client.get("/").get_data(as_text=True)
    block = re.search(r'name="employee_id".*?</select>', html, re.S).group(0)
    ids = [int(i) for i in re.findall(r'<option value="(\d+)"', block)]
    assert ids == list(range(1, 101)) and "Employee 100" in block


def test_an_employee_beyond_the_old_limit_of_20_can_raise_a_ticket(client, db_query):
    assert post_ticket(client, employee_id="100", subject="Raised by employee 100").status_code == 302
    assert db_query("SELECT employee_id FROM tickets WHERE ticket_id=501")[0]["employee_id"] == 100
