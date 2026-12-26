"""
repository.py - every SQL statement of the app lives here.

Rules followed in this file:
  * Values ALWAYS travel as %s parameters, never pasted into the SQL text (this is what stops SQL injection).
  * Table and column names are fixed text written by us - no user input ever becomes part of a table name.
  * Functions receive an open dictionary cursor; the caller (app.py) decides when to commit.
"""
from __future__ import annotations

from validation import COMPLETED_STATUSES

_EXISTS_SQL = {
    "employee": "SELECT 1 AS ok FROM employees WHERE employee_id = %s",
    "technician": "SELECT 1 AS ok FROM technicians WHERE technician_id = %s",
    "category": "SELECT 1 AS ok FROM categories WHERE category_id = %s",
}


def exists(cur, kind: str, value: int) -> bool:
    cur.execute(_EXISTS_SQL[kind], (value,))
    return cur.fetchone() is not None


def dashboard_data(cur) -> dict:
    """Everything the dashboard page needs (same data as before, plus the full employee list)."""
    cur.execute("""
        SELECT COUNT(*) AS total_tickets,
               COALESCE(SUM(CASE WHEN status IN ('Resolved', 'Closed') THEN 1 ELSE 0 END), 0) AS completed_tickets,
               COALESCE(SUM(CASE WHEN status NOT IN ('Resolved', 'Closed') THEN 1 ELSE 0 END), 0) AS pending_tickets,
               COALESCE(SUM(CASE WHEN priority = 'Critical' THEN 1 ELSE 0 END), 0) AS critical_tickets,
               ROUND(AVG(satisfaction_rating), 2) AS avg_satisfaction
        FROM tickets
    """)
    kpis = cur.fetchone()
    total = kpis["total_tickets"]
    completion_pct = round((kpis["completed_tickets"] / total) * 100, 2) if total else 0

    cur.execute("""
        SELECT t.ticket_id, t.subject, t.priority, t.status, t.created_at, c.category_name, tech.technician_name
        FROM tickets t
        JOIN categories c ON t.category_id = c.category_id
        JOIN technicians tech ON t.technician_id = tech.technician_id
        ORDER BY t.ticket_id DESC
        LIMIT 15
    """)
    recent = cur.fetchall()

    cur.execute("SELECT category_id, category_name FROM categories ORDER BY category_id")
    categories = cur.fetchall()
    cur.execute("SELECT technician_id, technician_name FROM technicians ORDER BY technician_id")
    technicians = cur.fetchall()
    # ALL employees (the old query had LIMIT 20, so 80 of the 100 employees could never raise a ticket)
    cur.execute("""
        SELECT e.employee_id, e.employee_name, d.department_name
        FROM employees e LEFT JOIN departments d ON d.department_id = e.department_id
        ORDER BY e.employee_id
    """)
    employees = cur.fetchall()

    return dict(kpis=kpis, completion_pct=completion_pct, recent_tickets=recent,
                categories=categories, technicians=technicians, employees=employees)


def get_sla(cur, priority: str):
    """The SLA row for a priority - the single source of truth (no hard-coded priority->id map any more)."""
    cur.execute("SELECT sla_id, resolution_hours FROM sla WHERE priority = %s", (priority,))
    return cur.fetchone()


def find_recent_duplicate(cur, clean: dict, since):
    """Id of a ticket with the same employee, category, priority and subject created since `since`, else None."""
    cur.execute("""
        SELECT ticket_id FROM tickets
        WHERE employee_id = %s AND category_id = %s AND priority = %s
          AND LOWER(subject) = LOWER(%s) AND created_at >= %s
        ORDER BY ticket_id DESC LIMIT 1
    """, (clean["employee_id"], clean["category_id"], clean["priority"], clean["subject"], since))
    row = cur.fetchone()
    return row["ticket_id"] if row else None


def insert_ticket(cur, clean: dict, sla_id: int, created_at) -> int:
    cur.execute("""
        INSERT INTO tickets (employee_id, technician_id, category_id, sla_id, subject, description,
                             priority, status, created_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, 'Open', %s)
    """, (clean["employee_id"], clean["technician_id"], clean["category_id"], sla_id,
          clean["subject"], clean["description"], clean["priority"], created_at))
    return cur.lastrowid


def get_ticket_for_update(cur, ticket_id: int):
    """Read a ticket and lock its row until commit/rollback, so two status changes cannot collide."""
    cur.execute("SELECT ticket_id, status, resolved_at FROM tickets WHERE ticket_id = %s FOR UPDATE", (ticket_id,))
    return cur.fetchone()


def set_status(cur, ticket_id: int, new_status: str, now) -> None:
    """
    resolved_at rules:
      * moving INTO Resolved/Closed  -> keep an existing resolved_at (Resolved -> Closed must not restart the
                                        clock); only fill it in if it was empty
      * moving to Open/Pending/In Progress (re-opening) -> clear resolved_at, because the ticket is not resolved
    """
    if new_status in COMPLETED_STATUSES:
        cur.execute("UPDATE tickets SET status = %s, resolved_at = COALESCE(resolved_at, %s) WHERE ticket_id = %s",
                    (new_status, now, ticket_id))
    else:
        cur.execute("UPDATE tickets SET status = %s, resolved_at = NULL WHERE ticket_id = %s",
                    (new_status, ticket_id))
