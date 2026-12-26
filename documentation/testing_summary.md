# Testing and Validation Summary

One page that says what has been tested, how, by whom, and what has **not** been tested. Detailed reports: [`flask_step2_test_report.md`](flask_step2_test_report.md), [`notebook_validation_report.md`](notebook_validation_report.md), [`sla_rules_and_correction.md`](sla_rules_and_correction.md).

No code-coverage measurement has been run, so no coverage percentage is claimed anywhere in this project.

## 1. Overview

| # | Layer | How it was checked | Result | Where |
| :-: | :--- | :--- | :--- | :--- |
| 1 | Manual functional tests (10 cases) | Executed by the project owner in the original version of the app | 10 recorded as Pass. **Not re-run since the application and notebook were changed** | `testing/test_cases.xlsx` |
| 2 | Manual defect log (3 defects) | Recorded by the project owner | 3 recorded as Closed; see section 2 | `testing/bug_reports.xlsx` |
| 3 | Automated Flask tests (pytest) | Real database, scratch database `itsm_test` | **97 passed**, MariaDB 10.11, Python 3.12 (first run during the Flask hardening, re-run again while verifying this documentation) | `tests/`, [report](flask_step2_test_report.md) |
| 4 | SQL scripts | Run on MariaDB 10.11: fresh build (8 / 100 / 8 / 8 / 4 / 500 rows), old uncorrected data rejected by the composite foreign key, migration script took 500 wrong rows to 0 | Passed | `sql/` |
| 5 | Cross-layer KPI consistency | `scripts/validate_kpis.py` compares raw CSVs, cleaned CSV, dashboard data and MySQL (21 KPIs) | All equal; also detects the old wrong data (11 KPIs differed) | `scripts/validate_kpis.py` |
| 6 | Notebook | `scripts/validate_notebook.py`: fresh kernel, no errors or warnings, 12 charts, KPIs equal other sources, CSV files unchanged | 9 of 9 checks (10 of 10 with MySQL); also passed on pandas 2.3.3 | [report](notebook_validation_report.md) |
| 7 | Dashboard logic | One-off simulated-browser run (jsdom) over 585 filter combinations × 5 pages, KPI cards compared with pandas | 0 mismatches in 5,265 values, 0 script errors. **This test script is not stored in the repository** and cannot be re-run from it | Step 4 work |

Layers 3, 5 and 6 can be repeated at any time: `python -m pytest tests -q`, `python scripts/validate_kpis.py`, `python scripts/validate_notebook.py`.

## 2. Manual test records versus the current project

The two Excel workbooks were written before the Flask application and the notebook were rebuilt. They have **not been edited**. Where the current behaviour differs, this table says so:

| Record | Status in workbook | Today |
| :--- | :--- | :--- |
| TC-01 start app and open dashboard | Pass | The app now needs a `.env` file (or `DB_PASSWORD`) first |
| TC-02 KPI accuracy | Pass | Still the expected values (500 / 200 / 300 / 40% / 4.00 / 125); also checked by tests 3 and 5 |
| TC-03, TC-05, TC-06, TC-07 create ticket, update status, recent tickets, priority badges | Pass | Behaviour kept; covered by automated tests |
| TC-04 mandatory fields | Pass | Browser check still exists; the server now validates too |
| TC-08 SLA mapping (Critical → 1) | Pass | Covered by automated tests for all four priorities |
| TC-09 export of `cleaned_itsm_data.csv` from the notebook's last cell | Pass | **Outdated:** the notebook no longer overwrites the file by default. The file is rebuilt by `scripts/apply_sla_correction.py` and the notebook only verifies it |
| TC-10 wrong password gives ProgrammingError 1045 | Pass | **Outdated:** the app now shows a friendly "Database unavailable" page and logs the reason |
| BUG-01 file not found when loading data | Closed | The original fix was replaced by a search for the `database/` folder |
| BUG-02 Seaborn FutureWarning | Closed | The warning was still present in the original notebook; the rebuilt notebook produces no warnings |
| BUG-03 access denied (placeholder password) | Closed | The original fix was typing the password into the code; the password now comes from `.env` |

Updating the workbooks, adding new manual cases (empty fields, duplicates, database failure) and re-running all of them is **not done yet**.

## 3. What is NOT tested

* MySQL 8.0 (everything automated ran on MariaDB 10.11).
* Windows and macOS. The project owner reports running the notebook locally on Python 3.14.2; this was not independently verified.
* Real browsers: the dashboard's appearance, the Flask pages' appearance, the JavaScript that disables the submit button, and phone screens.
* Load, performance, security and accessibility testing.
* Several application processes at once (the duplicate guard works inside one process).
* The live GitHub Pages dashboard link.
* The 24 original analytical SQL queries: they are not in the repository, so they could not be tested.
