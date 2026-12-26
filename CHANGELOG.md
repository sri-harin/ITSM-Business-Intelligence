# Changelog

## Step 5 — Documentation and README finalization

Documentation only: no application code, SQL, notebook, dashboard, dataset or test file was changed.

### Changed
- **`README.md`** rewritten into the 20 sections requested (problem statement, objectives, features, architecture diagram, schema overview, dataset, SQL / Python / Flask / dashboard descriptions, KPIs and insights, setup, run, structure, testing summary, limitations, future enhancements, author). Corrected statements that were not supported: the "MySQL 8.0" badge (not validated), "Python 3.10+" (not tested), "sortable technician **and department** tables" (only the technician table sorts), "no installation required" for the dashboard (it needs internet for Chart.js, Tailwind and Google Fonts), and the "breach hotspot" insight, which now carries the technician caveat below.
- **`documentation/sla_rules_and_correction.md`**: added why technician breach counts are not a performance measure (each technician handles one priority) with a verified table.
- **`documentation/notebook_validation_report.md`**: records the owner-reported Python 3.14.2 run as unverified and flags the notebook's technician commentary.
- **`documentation/database_schema.md`**: states where the scripts were tested, links to the new documents.
- `CHANGELOG.md`: this entry.

### Added
- `documentation/data_dictionary.md` — columns, merged file, KPI definitions, patterns of the synthetic data.
- `documentation/setup_guide.md` — database, `.env`, Flask, notebook, dashboard, checks, troubleshooting.
- `documentation/testing_summary.md` — every test layer, what each proves, what is not tested, and which manual test records are now outdated.

### Findings recorded while auditing (no data or code changed)
- Each technician handles exactly one category and one priority; each department raises exactly one priority and two categories; technician "specialization" never matches the category handled. Details in the data dictionary.

## Step 3 — Python analysis notebook

### Changed (`python_analysis/ITSM_Data_Analysis.ipynb`)
- Rebuilt as 67 cells (30 Markdown explanations, 37 code cells) in the 20 requested sections, replacing the original 8 undocumented code cells. The original analysis (merge of six tables, KPIs, status/priority/department/category/technician/month views, SLA, CSAT) is kept and extended.
- **Paths:** the hard-coded `C:\Users\...` search list is replaced by a search for the project's `database/` folder, so it runs from the project root or from `python_analysis/`.
- **Warnings:** the Seaborn `palette` without `hue` FutureWarning is fixed (the notebook now produces no warnings).
- **Data checks added:** 29 data-quality checks (keys, links between tables, allowed values, dates, SLA mapping), missing-value and duplicate analysis, merge verification (`validate="m:1"`) and comparison with `cleaned_itsm_data.csv`.
- **SLA logic:** SLA target comes from the ticket's priority; compliance is calculated on completed tickets only and unresolved tickets are labelled "Not evaluated"; CSAT ignores empty ratings.
- **Charts:** 12 (was 4), including all eight requested chart types.
- **Safety:** the notebook never writes to `database/` (the optional export is switched off by default) and proves at the end that no CSV changed.
- Removed an unprofessional non-English print message and the empty last cell; saved outputs are now from a fresh, warning-free run.

### Added
`scripts/validate_notebook.py` (fresh-kernel execution + 9 automatic checks), `documentation/notebook_validation_report.md`.

### Not changed
Flask files, SQL scripts and schema, dashboard, CSV data, SLA mapping, requirements.

## Step 2 — Flask application hardening

### Changed (`app/app.py`, `app/templates/index.html`)
- **Credentials:** the hard-coded `root` / `root` login is gone. Settings come from environment variables or a private `.env` file (`DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `SECRET_KEY`, `FLASK_DEBUG`). The app will not start without `DB_PASSWORD`.
- **Debug mode:** `app.run(debug=True)` replaced by `FLASK_DEBUG` (off by default).
- **Validation:** every field of the new-ticket form and the status value are checked on the server (length, characters, allowed values, ids must exist). Errors are shown on the page and the form keeps what was typed.
- **SQL:** all statements are in `repository.py` and pass values as `%s` parameters. The priority → SLA id map is no longer hard-coded; the id is read from the `sla` table.
- **Connection errors:** a friendly "Database unavailable" page (HTTP 503) instead of a crash; details go to the log, never to the browser.
- **Duplicates:** an identical ticket (same employee, category, priority, subject) within 5 minutes is refused; the submit button is disabled after the first click; a lock stops simultaneous double submits.
- **`resolved_at`:** cleared when a ticket is re-opened; kept when Resolved → Closed (the old code reset the clock).
- **Employee dropdown:** now lists all 100 employees with their department (the old `LIMIT 20` hid 80).
- **Organisation:** the single file was split into `config.py`, `db.py`, `validation.py`, `repository.py` and `app.py`; added `templates/error.html`.
- **Extra security (not in the original list):** a per-session form token (CSRF) on both forms, a 64 KB request-size limit, and secure cookie settings.

### Added
`.env.example`, `requirements-dev.txt`, `tests/` (97 automated tests), `documentation/flask_step2_test_report.md`; `python-dotenv` in `requirements.txt`.

### Not changed
Database schema, the notebook, the dashboard, the QA workbooks.

## Step 1 + Step 4 — repository basics and dashboard data correction

### Fixed
- **SLA mapping:** all 500 tickets had an `sla_id` belonging to a different priority. `sla_id` is now derived from `priority` (Critical 4 h, High 8 h, Medium 24 h, Low 48 h) in `database/tickets.csv`; `database/cleaned_itsm_data.csv` was rebuilt (only `sla_id`, `sla_target_hours`, `sla_breached` changed). Details: `documentation/sla_rules_and_correction.md`.
- **Dashboard data:** `powerbi/interactive_dashboard.html` generated random tickets instead of reading the dataset. It now embeds the real 500 rows. Design, five pages and filters are unchanged.
- **Dashboard SLA maths:** compliance and breach % are now calculated over completed tickets only; average CSAT and resolution hours only over completed tickets; empty selections show `n/a` instead of misleading zeros.
- **README:** removed claims that were not supported (Power BI Desktop in the tech stack, "validated entirely by the verified pipeline", "100% passed", "input validation"); corrected the SLA insights; added install steps, structure and known limitations.

### Added
- `sql/01_create_schema.sql`, `02_load_data.sql`, `03_fix_sla_mapping.sql`, `04_kpi_validation.sql`, `sql/analysis/README.md`
- `scripts/apply_sla_correction.py`, `scripts/build_dashboard_data.py`, `scripts/validate_kpis.py`
- `documentation/database_schema.md`, `documentation/sla_rules_and_correction.md`
- `requirements.txt` (was empty), expanded `.gitignore`

### Not changed (later steps)
`app/app.py`, `app/templates/index.html`, the notebook, the QA workbooks, the screenshot files.
