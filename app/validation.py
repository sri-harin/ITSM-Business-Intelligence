"""
validation.py - checks everything the user types, BEFORE it gets near the database.

Pure Python (no database), so it is easy to unit-test. Whether an employee/technician/category id really
exists is checked separately in app.py using the database.
"""
from __future__ import annotations

import re

PRIORITIES = ("Critical", "High", "Medium", "Low")
STATUSES = ("Open", "Pending", "In Progress", "Resolved", "Closed")
COMPLETED_STATUSES = ("Resolved", "Closed")

SUBJECT_MIN, SUBJECT_MAX = 3, 200          # tickets.subject is VARCHAR(200)
DESCRIPTION_MIN, DESCRIPTION_MAX = 5, 2000  # tickets.description is TEXT; 2000 keeps tickets readable
MAX_ID = 2_147_483_647                      # largest INT value

_ID_PATTERN = re.compile(r"[0-9]{1,10}")    # ASCII digits only


def _has_control_characters(text: str, allow_newlines: bool) -> bool:
    for ch in text:
        code = ord(ch)
        if allow_newlines and ch in "\n\r\t":
            continue
        if code < 32 or code == 127:
            return True
    return False


def parse_id(raw, label: str):
    """Return (int, None) for a valid positive id, else (None, error message)."""
    text = (raw or "").strip()
    if not text:
        return None, f"Please choose a {label}."
    if not _ID_PATTERN.fullmatch(text) or not (1 <= int(text) <= MAX_ID):
        return None, f"The selected {label} is not valid."
    return int(text), None


def clean_text(raw, label: str, minimum: int, maximum: int, allow_newlines: bool):
    """Return (clean text, None) or (None, error message)."""
    text = (raw or "").strip()
    if not text:
        return None, f"{label} cannot be empty."
    if _has_control_characters(text, allow_newlines):
        return None, f"{label} contains characters that are not allowed."
    if not allow_newlines:
        text = re.sub(r"\s+", " ", text)           # single line: collapse runs of spaces
    if len(text) < minimum:
        return None, f"{label} must be at least {minimum} characters."
    if len(text) > maximum:
        return None, f"{label} must be at most {maximum} characters (you typed {len(text)})."
    return text, None


def validate_ticket_form(form):
    """Check the 'new ticket' form. Returns (clean_values, list_of_error_messages)."""
    errors, clean = [], {}

    for field, label in (("employee_id", "employee"), ("technician_id", "technician"), ("category_id", "category")):
        value, error = parse_id(form.get(field), label)
        if error:
            errors.append(error)
        clean[field] = value

    subject, error = clean_text(form.get("subject"), "Subject", SUBJECT_MIN, SUBJECT_MAX, allow_newlines=False)
    if error:
        errors.append(error)
    clean["subject"] = subject

    description, error = clean_text(form.get("description"), "Description", DESCRIPTION_MIN, DESCRIPTION_MAX,
                                    allow_newlines=True)
    if error:
        errors.append(error)
    clean["description"] = description

    priority = (form.get("priority") or "").strip()
    if priority not in PRIORITIES:
        errors.append("Priority must be one of: " + ", ".join(PRIORITIES) + ".")
        priority = None
    clean["priority"] = priority

    return clean, errors


def validate_status(raw):
    """Return (status, None) or (None, error message). Only the five known statuses are accepted."""
    status = (raw or "").strip()
    if status not in STATUSES:
        return None, "Status must be one of: " + ", ".join(STATUSES) + "."
    return status, None
