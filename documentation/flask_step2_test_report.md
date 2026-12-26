# Flask Hardening (Step 2) — Test Report

Honest record of what was **executed** and what was **not**. Nothing below is claimed unless it was actually run.

**Environment used:** Python 3.12, Flask 3.1.3, mysql-connector-python 26.10.0, pytest 9.2.0, **MariaDB 10.11** (MySQL-compatible) on Linux.
**Not available:** MySQL 8.0 itself, a Windows machine, a real browser.

## A. Executed — automated tests (`python -m pytest tests`) — 97 passed

| # | Improvement | What the tests prove | Tests |
| :-: | :--- | :--- | :-: |
| 1–2 | Credentials from environment, no hard-coded password | App refuses to start without `DB_PASSWORD`; settings are read from the environment; an empty password is accepted only if set on purpose; no `password = "..."` literal exists in any `app/*.py` file | 5 |
| 3 | Input validation | 22 bad values rejected by the validator; 16 bad forms rejected by the server with HTTP 400 and **no row saved** (blank, spaces only, too short/long, bad priority, non-numeric/zero/`1 OR 1=1`/unknown ids, null byte); missing fields rejected; unknown status rejected and ticket unchanged; unknown ticket id gives 404; missing/wrong CSRF token gives 400; 70 KB request gives 413; typed values are kept when a form is rejected | 61 |
| 4 | SQL injection | `'); DROP TABLE tickets; --` as subject/description is stored as plain text and the table survives (501 rows); injection text as a status is rejected; HTML in a subject is escaped on the page; repository source contains no f-string / `%` / `.format` SQL | 3 |
| 5 | Connection errors | Server not reachable and wrong password both give HTTP 503 with a friendly page on `GET /`, `POST /add_ticket`, `POST /update_status`; page contains no traceback, no module names and not the password; an unexpected internal error gives a generic 500 page without the exception text | 3 |
| 6 | Duplicate submissions | Same ticket twice → one row (2nd gets 409); capital letters/extra spaces ignored; different subject/employee/category/priority is allowed; allowed again after the time window; check can be switched off (`DUPLICATE_WINDOW_MINUTES=0`); **8 simultaneous identical submissions → exactly 1 ticket** | 6 |
| 7 | Debug off | `debug` is off by default and in the created app; only `FLASK_DEBUG=1` turns it on; no `debug=True` in the source | 3 |
| 8 | `resolved_at` on re-open | Resolved → Open/Pending/In Progress clears `resolved_at`; Resolved → Closed keeps the original time; resolving again sets a new time ≥ `created_at`; same status = no change | 4 |
| 9 | Employee dropdown | Page lists all 100 employees (ids 1–100); employee 100 (impossible before) can raise a ticket | 2 |
| – | Existing features unchanged | KPI cards show 500 / 200 / 300 / 40.00% / 4.00/5 / 125; recent-15 table, newest first; priority badges; new ticket gets SLA 1/2/3/4 for Critical/High/Medium/Low with status Open and empty resolved_at/rating; success message; ticket shows up in table and KPIs; status → Resolved saves `resolved_at` | 10 |

**Do the tests really detect bugs?** I re-introduced four old defects one at a time and re-ran the suite: re-opened tickets keeping `resolved_at` (1 test failed), `LIMIT 20` back on the dropdown (1 failed), duplicate check removed (3 failed), a hard-coded password (2 failed). With the code restored all 97 passed again.

## B. Executed — manual smoke tests with the real server (`python app/app.py`)

| Check | Result |
| :--- | :--- |
| Start with no password anywhere | Exits with code 1 and a clear message |
| Start with environment variables | HTTP 200; log shows `Debug mode: off`; KPI cards 500 / 200 / 300 / 40.00% / 4.00/5 / 125 |
| POST without form token | HTTP 400 |
| Unknown URL | Friendly 404 page, no traceback |
| MySQL shut down while the app is running | HTTP 503 "Database unavailable", no traceback; reason written to the log (no password); after MySQL restarted, the same running app returned 200 again |
| Settings from a `.env` file | HTTP 200 |
| `FLASK_DEBUG=1` | Debug mode on, with a warning in the log |
| Least-privilege MySQL user (`SELECT` on all tables, `INSERT`/`UPDATE` on `tickets` only) | Dashboard loads; ticket creation, Resolved, Closed and Open status changes all worked; the duplicate guard also fired for a repeated ticket |

## C. NOT executed (recommendations / still to do)

* **MySQL 8.0:** the code uses only standard SQL (`COALESCE`, `LOWER`, `FOR UPDATE`, `%s` parameters) and was run on MariaDB 10.11, not on MySQL 8.0. Please run `python -m pytest tests` on your MySQL 8.0 and tell me the result.
* **Real browser checks:** the double-click button lock (JavaScript), message colours, the form re-opening after an error, and the look on mobile were not visually checked; only the generated HTML was tested.
* **Several app processes** (e.g. a production server with multiple workers): the lock that stops simultaneous duplicates works inside one process. A permanent guarantee would need a database-level rule (a schema change, which was deliberately not made).
* **Production deployment** (waitress/gunicorn, HTTPS, reverse proxy) and a security scan.
* The 10 manual test cases in `testing/test_cases.xlsx` were not re-run and not edited (Step 7).

## D. Decision for you

When a *Resolved* ticket that already has a satisfaction rating is re-opened, only `resolved_at` is cleared; the old rating stays, so it still counts in "Avg Satisfaction". The seeded data has ratings only on completed tickets. If you want a re-opened ticket to lose its rating too, say so and I will add it (one more line plus a test).
