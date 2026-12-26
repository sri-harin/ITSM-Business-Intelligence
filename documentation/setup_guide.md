# Setup Guide — Database, Flask Application, Notebook and Dashboard

Step-by-step instructions to run every part of the project on your own computer. The commands were executed on Linux with MariaDB 10.11 (MySQL-compatible) and Python 3.12. The Windows / PowerShell variants are shown for convenience and were **not** executed by the author of this guide; MySQL 8.0 itself has not been tested either (see [`testing_summary.md`](testing_summary.md)).

## 1. What you need

| Requirement | Notes |
| :--- | :--- |
| Python 3 | Executed with 3.12; the project owner reports running the notebook on 3.14.2 |
| MySQL server | MySQL 8.0 is the target. The scripts were tested on MariaDB 10.11 only |
| MySQL command-line client | `mysql` (any recent version) |
| Git | to clone the repository |
| A web browser with internet access | the dashboard loads Chart.js, Tailwind CSS and Google Fonts from the internet |

## 2. Get the code and install the Python packages

```bash
git clone https://github.com/sri-harin/ITSM-Business-Intelligence.git
cd ITSM-Business-Intelligence
python -m venv .venv
.venv\Scripts\activate            # Windows. macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

`requirements.txt` installs Flask, mysql-connector-python, python-dotenv, pandas, NumPy, Matplotlib, Seaborn and Jupyter Notebook. `requirements-dev.txt` adds pytest.

## 3. Create the database

Run these from the **project root** (the load script uses the relative path `database/...`). Enter your MySQL password when asked.

```bash
mysql --local-infile=1 -u root -p < sql/01_create_schema.sql
mysql --local-infile=1 -u root -p < sql/02_load_data.sql
```

**PowerShell** does not support the `<` operator. Use this form instead; it works in every shell:

```bash
mysql --local-infile=1 -u root -p -e "source sql/01_create_schema.sql"
mysql --local-infile=1 -u root -p -e "source sql/02_load_data.sql"
```

Both forms were run on MariaDB 10.11 and both end with this row-count check:

| departments | employees | technicians | categories | sla | tickets |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 8 | 100 | 8 | 8 | 4 | 500 |

Notes

* `01_create_schema.sql` never drops anything (`CREATE ... IF NOT EXISTS`). `02_load_data.sql` is meant for **empty** tables; the file contains an optional, commented-out reset block.
* MySQL 8.0 switches `LOAD DATA LOCAL` off on the server by default. If the load is refused, ask the server administrator to enable `local_infile` (`SET GLOBAL local_infile = 1;`). This is MySQL documented behaviour and was not reproduced here.
* `LOAD DATA LOCAL` skips rows that break a rule instead of stopping. If the `tickets` count is not 500, read the warnings printed by `02_load_data.sql`.
* You already have a database with the old (wrong) SLA ids? Use `sql/03_fix_sla_mapping.sql` (see [`sla_rules_and_correction.md`](sla_rules_and_correction.md)).

## 4. Configure the Flask application

The database password is never written in the code. Create your private settings file:

```bash
copy .env.example .env            # macOS/Linux: cp .env.example .env
```

Edit `.env`. `.env` is listed in `.gitignore` and must never be committed.

| Variable | Default | Meaning |
| :--- | :--- | :--- |
| `DB_PASSWORD` | **none, required** | MySQL password. The app refuses to start without it. An empty value is accepted only if you set it explicitly |
| `DB_HOST` / `DB_PORT` | `localhost` / `3306` | Where MySQL runs |
| `DB_USER` / `DB_NAME` | `root` / `itsm_db` | Login and database |
| `SECRET_KEY` | random per run | Signs the session cookie (flash messages, form token). Set a fixed long random value if you want forms to survive an app restart. Generate one: `python -c "import secrets; print(secrets.token_hex(32))"` |
| `FLASK_DEBUG` | `0` (off) | Set `1` only on your own computer |
| `FLASK_HOST` / `FLASK_PORT` | `127.0.0.1` / `5000` | Address of the app |
| `DUPLICATE_WINDOW_MINUTES` | `5` | Identical tickets inside this window are refused; `0` switches the check off |
| `DB_CONNECT_TIMEOUT` | `5` | Seconds to wait for MySQL |

Optional, recommended: let the app use a MySQL account with only the rights it needs. The app reads every table and writes only to `tickets`:

```sql
CREATE USER 'itsm_app'@'localhost' IDENTIFIED BY 'choose-a-strong-password';
GRANT SELECT ON itsm_db.* TO 'itsm_app'@'localhost';
GRANT INSERT, UPDATE ON itsm_db.tickets TO 'itsm_app'@'localhost';
```

(Executed on MariaDB 10.11: the dashboard page, ticket creation and Resolved / Closed / Open status changes all worked with this account.) Then set `DB_USER=itsm_app` and the matching `DB_PASSWORD` in `.env`.

## 5. Run the Flask application

```bash
python app/app.py
```

Open <http://127.0.0.1:5000>. You will see the KPI cards (total, completed, pending, completion %, average CSAT, critical), the **+ New Ticket** form and the 15 most recent tickets with a status drop-down. Stop the app with `Ctrl + C`.

What the application checks for you

| Situation | What you see |
| :--- | :--- |
| Invalid or missing form values | Red message(s); the form re-opens with your values kept (HTTP 400) |
| Same employee, category, priority and subject submitted again within 5 minutes | Message naming the existing ticket; nothing is saved (HTTP 409) |
| Status changed to the status it already has | Yellow message; nothing changes |
| Ticket moved from Resolved/Closed back to Open, Pending or In Progress | `resolved_at` is cleared and the message says so |
| MySQL stopped or wrong password | "Database unavailable" page (HTTP 503); details are in the console log only |
| Form older than the browser session / missing form token | "Your form has expired or is invalid" page (HTTP 400); reload the dashboard |

## 6. Run the notebook

```bash
jupyter notebook python_analysis/ITSM_Data_Analysis.ipynb
```

Choose **Kernel → Restart & Run All**. The notebook finds `database/` from the project root or from `python_analysis/`, only reads the CSV files, and finishes with a list of self-checks. To run it automatically and check the result: `python scripts/validate_notebook.py` (details in [`notebook_validation_report.md`](notebook_validation_report.md)).

If you set `DB_PASSWORD` (and, if different from the defaults, `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_NAME`) the last section also compares the Python results with MySQL:

```bash
set DB_PASSWORD=your_password       # PowerShell: $env:DB_PASSWORD="your_password"   macOS/Linux: export DB_PASSWORD=your_password
```

## 7. Open the dashboard

Double-click `powerbi/interactive_dashboard.html`, or use the GitHub Pages link in the README. It needs no server and no database: the 500 tickets are embedded in the file. After changing the CSV data, regenerate the embedded data with:

```bash
python scripts/apply_sla_correction.py     # rebuilds cleaned_itsm_data.csv from the six tables (applies the SLA rule)
python scripts/build_dashboard_data.py     # embeds cleaned_itsm_data.csv in the dashboard HTML
```

Both scripts rewrite files inside the project (`tickets.csv` / `cleaned_itsm_data.csv`, and the dashboard HTML). They are safe to run again but you only need them if you change the data.

## 8. Run the checks

```bash
pip install -r requirements-dev.txt
set DB_PASSWORD=your_password        # PowerShell: $env:DB_PASSWORD="your_password"   macOS/Linux: export DB_PASSWORD=your_password
python -m pytest tests -q            # 97 tests; builds a scratch database named itsm_test, leaves itsm_db alone
python scripts/validate_kpis.py      # same KPIs in raw CSVs, cleaned CSV, dashboard (+ MySQL when DB_PASSWORD is set)
python scripts/validate_notebook.py  # runs the notebook in a fresh kernel and checks it
```

The pytest run and both scripts were executed successfully for this guide (Linux, Python 3.12, MariaDB 10.11): 97 tests passed, all KPI checks passed, 10 of 10 notebook checks passed.

## 9. Troubleshooting

| Symptom | Likely cause and fix |
| :--- | :--- |
| `Configuration error: DB_PASSWORD is not set ...` when starting the app | Create `.env` (section 4) or set the `DB_PASSWORD` environment variable |
| Browser shows **Database unavailable** | MySQL is not running, or the `DB_*` values in `.env` are wrong. The console log has the real reason |
| Row count of `tickets` after `02_load_data.sql` is not 500 | Read the warnings printed by the script; the data files may have been changed |
| "Loading local data is disabled" | Enable `local_infile` on the server and use `--local-infile=1` on the client (section 3) |
| "Your form has expired or is invalid" | Reload the dashboard page and submit again |
| Port 5000 already in use | Set `FLASK_PORT=5001` in `.env` |
| Tests are *skipped* | `DB_PASSWORD` is not set or MySQL is not reachable |
| `pytest` refuses to start | The scratch database must be named like `itsm_test`; `TEST_DB_NAME` must contain "test" and differ from `DB_NAME` |

## 10. Before using this anywhere other than your own computer

The application is a demonstration: it has **no user login**, runs on Flask's built-in development server, and its duplicate protection works inside one process only. A real deployment would need authentication, a production web server, HTTPS and a security review.
