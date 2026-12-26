"""
app.py - Enterprise ITSM & BI System (Flask web app).

Run from the project root:   python app/app.py
Settings come from environment variables / the .env file (see .env.example and config.py).

Files in this folder:
  config.py      settings from environment variables (no hard-coded password)
  db.py          MySQL connections + connection-error handling
  validation.py  checks on what the user types
  repository.py  all SQL statements (parameterised)
  app.py         the web pages (this file)
"""
from __future__ import annotations

import hmac
import logging
import secrets
import threading
from datetime import datetime, timedelta

import mysql.connector
from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.exceptions import HTTPException

import db
import repository as repo
from config import ConfigError, Settings, load_settings
from validation import PRIORITIES, STATUSES, validate_status, validate_ticket_form

log = logging.getLogger(__name__)


def _now() -> datetime:
    """Current time without fractions of a second (MySQL DATETIME stores whole seconds)."""
    return datetime.now().replace(microsecond=0)


def create_app(settings: Settings | None = None) -> Flask:
    settings = settings or load_settings()
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=settings.secret_key,
        DEBUG=settings.debug,
        MAX_CONTENT_LENGTH=64 * 1024,          # reject huge form posts (64 KB is plenty for a ticket)
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    # Only one ticket is checked-and-inserted at a time inside this process, so a double click that sends the same
    # form twice at the same moment cannot create two tickets.
    ticket_lock = threading.Lock()

    # ------------------------------------------------------------------ helpers
    def csrf_token() -> str:
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)
        return session["csrf_token"]

    @app.context_processor
    def template_globals():
        return dict(csrf_token=csrf_token, statuses=STATUSES, priorities=PRIORITIES)

    @app.before_request
    def protect_posts():
        """Every form must carry the secret token of the current session (blocks forged cross-site posts)."""
        if request.method == "POST":
            sent = request.form.get("csrf_token", "").encode()
            expected = session.get("csrf_token", "").encode()
            if not expected or not hmac.compare_digest(sent, expected):
                abort(400, description="Your form has expired or is invalid. Please go back to the dashboard, "
                                       "reload the page and try again.")

    def render_dashboard(cur, form=None, form_open=False):
        return render_template("index.html", form=form or {}, form_open=form_open, **repo.dashboard_data(cur))

    # ------------------------------------------------------------------ pages
    @app.route("/")
    def dashboard():
        with db.session(settings) as conn:
            cur = conn.cursor(dictionary=True)
            return render_dashboard(cur)

    @app.route("/add_ticket", methods=["POST"])
    def add_ticket():
        clean, errors = validate_ticket_form(request.form)
        status_code = 400
        ticket_id = None

        with db.session(settings) as conn:
            cur = conn.cursor(dictionary=True)

            if not errors:  # the chosen ids must exist in the database
                for kind, field, label in (("employee", "employee_id", "employee"),
                                           ("technician", "technician_id", "technician"),
                                           ("category", "category_id", "category")):
                    if not repo.exists(cur, kind, clean[field]):
                        errors.append(f"The selected {label} does not exist.")

            sla = None
            if not errors:  # SLA is looked up from the sla table by priority (Critical 4h, High 8h, ...)
                sla = repo.get_sla(cur, clean["priority"])
                if sla is None:
                    errors.append(f"No SLA rule is defined for priority {clean['priority']}. Ask the administrator.")
                    status_code = 500

            if not errors:
                with ticket_lock:
                    conn.rollback()  # start a fresh view of the data so tickets saved a moment ago are visible
                    window = timedelta(minutes=settings.duplicate_window_minutes)
                    # DUPLICATE_WINDOW_MINUTES=0 switches the duplicate check off
                    duplicate = (repo.find_recent_duplicate(cur, clean, _now() - window)
                                 if settings.duplicate_window_minutes else None)
                    if duplicate:
                        errors.append(f"This looks like a duplicate: ticket #{duplicate} with the same employee, "
                                      f"category, priority and subject was created in the last "
                                      f"{settings.duplicate_window_minutes} minutes. No new ticket was created.")
                        status_code = 409
                    else:
                        ticket_id = repo.insert_ticket(cur, clean, sla["sla_id"], _now())
                        conn.commit()

            if errors:
                for message in errors:
                    flash(message, "error")
                # show the page again with what the user typed, so nothing has to be re-entered
                return render_dashboard(cur, form=request.form, form_open=True), status_code

        flash(f"Ticket #{ticket_id} created (priority {clean['priority']}, SLA target "
              f"{sla['resolution_hours']} hours).", "success")
        return redirect(url_for("dashboard"))

    @app.route("/update_status/<int:ticket_id>", methods=["POST"])
    def update_status(ticket_id: int):
        new_status, error = validate_status(request.form.get("status"))

        with db.session(settings) as conn:
            cur = conn.cursor(dictionary=True)
            if error:
                flash(error, "error")
                return render_dashboard(cur), 400

            ticket = repo.get_ticket_for_update(cur, ticket_id)
            if ticket is None:
                conn.rollback()
                flash(f"Ticket #{ticket_id} does not exist.", "error")
                return render_dashboard(cur), 404

            old_status = ticket["status"]
            if old_status == new_status:
                conn.rollback()
                flash(f"Ticket #{ticket_id} is already {new_status}. Nothing was changed.", "warning")
                return redirect(url_for("dashboard"))

            repo.set_status(cur, ticket_id, new_status, _now())
            conn.commit()

        message = f"Ticket #{ticket_id} changed from {old_status} to {new_status}."
        if old_status in ("Resolved", "Closed") and new_status not in ("Resolved", "Closed"):
            message += " It was re-opened, so its resolved time was cleared."
        flash(message, "success")
        return redirect(url_for("dashboard"))

    # ------------------------------------------------------------------ errors (friendly pages, no stack traces)
    @app.errorhandler(db.DatabaseUnavailable)
    def database_unavailable(exc):
        return render_template("error.html", code=503, title="Database unavailable",
                               message="The application cannot reach the MySQL database right now. Check that "
                                       "MySQL is running and that the DB_* settings in your .env file are correct, "
                                       "then reload this page."), 503

    @app.errorhandler(mysql.connector.Error)
    def database_error(exc):
        log.exception("Database error: %s", exc)
        return render_template("error.html", code=500, title="Database error",
                               message="Something went wrong while talking to the database. Nothing was changed "
                                       "unless you see a success message. Please try again."), 500

    @app.errorhandler(HTTPException)
    def http_error(exc):
        return render_template("error.html", code=exc.code, title=exc.name, message=exc.description), exc.code

    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    try:
        config = load_settings()
    except ConfigError as problem:
        raise SystemExit(f"Configuration error: {problem}")
    if config.debug:
        log.warning("FLASK_DEBUG is ON - use this only on your own computer, never on a shared/public server.")
    create_app(config).run(host=config.host, port=config.port, debug=config.debug)
