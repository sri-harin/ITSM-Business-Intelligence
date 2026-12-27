<div align="center">

# Enterprise IT Service Management (ITSM) & Business Intelligence System

**A portfolio project that turns 500 synthetic IT support tickets into SLA, workload and satisfaction insights, using a MySQL database, Python analysis, a Flask ticket application and an interactive dashboard.**

[![Live Dashboard](https://img.shields.io/badge/LIVE%20DASHBOARD-OPEN-2563EB?style=for-the-badge&logo=googlechrome&logoColor=white)](https://sri-harin.github.io/ITSM-Business-Intelligence/powerbi/interactive_dashboard.html)
[![GitHub Repo](https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/sri-harin/ITSM-Business-Intelligence)

![MySQL](https://img.shields.io/badge/MySQL-database-4479A1?style=flat-square&logo=mysql&logoColor=white)
![Python](https://img.shields.io/badge/Python-3-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-web%20app-000000?style=flat-square&logo=flask&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-dashboard-FF6384?style=flat-square&logo=chartdotjs&logoColor=white)

</div>

> **Please read first:** all data in this project is **synthetic**. It was generated for this portfolio, follows very regular rules (see [Dataset Description](#dataset-description)) and does not describe a real company. Findings describe this dataset only.

## Table of Contents

1. [Project Overview](#project-overview)
2. [Business Problem Statement](#business-problem-statement)
3. [Project Objectives](#project-objectives)
4. [Key Features](#key-features)
5. [Technology Stack](#technology-stack)
6. [System Architecture](#system-architecture)
7. [Database Schema Overview](#database-schema-overview)
8. [Dataset Description](#dataset-description)
9. [SQL Analysis Capabilities](#sql-analysis-capabilities)
10. [Python EDA and Analysis](#python-eda-and-analysis)
11. [Flask Application Functionality](#flask-application-functionality)
12. [Interactive Dashboard](#interactive-dashboard)
13. [Key KPIs and Business Insights](#key-kpis-and-business-insights)
14. [Installation and Setup](#installation-and-setup)
15. [How to Run the Project](#how-to-run-the-project)
16. [Project Folder Structure](#project-folder-structure)
17. [Testing and Validation Summary](#testing-and-validation-summary)
18. [Known Limitations](#known-limitations)
19. [Future Enhancements](#future-enhancements)
20. [Author](#author)

---

## Project Overview

The **Enterprise ITSM & Business Intelligence System** follows IT support tickets from raising a request to measuring how well the support team performed. It combines:

* a **MySQL** database with six related tables and enforced business rules,
* a **Python / Jupyter** analysis with data-quality checks and 12 charts,
* a **Flask** web application to view KPIs, create tickets and update their status,
* a standalone **interactive dashboard** (5 pages, Month / Department / Priority filters),
* **validation scripts and automated tests** that check that every part reports the same numbers.

At a glance (January–December 2025 data):

| Total tickets | Completed | Pending | Completion rate | SLA breaches | SLA compliance | Average CSAT |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **500** | **200** | **300** | **40.00 %** | **155** (of 200 completed) | **22.50 %** | **4.00 / 5** |

## Business Problem Statement

An IT support team needs answers to everyday management questions: *How many requests are waiting? Are urgent problems fixed within the promised time? Is the work spread fairly? Are employees satisfied?* Answering them from raw ticket exports is slow and error-prone, and different reports often show different numbers for the same thing.

This project simulates that situation with synthetic data. It shows how to store tickets in a relational database, define the **SLA** (Service Level Agreement) rule once, calculate the same KPIs consistently in SQL, Python, a web application and a dashboard, and prove that they agree.

## Project Objectives

1. Design a relational database for IT tickets with rules the database itself enforces.
2. Check and clean the data, and document its structure.
3. Measure completion, SLA compliance, resolution time and customer satisfaction (CSAT).
4. Provide a small web application for working with tickets.
5. Present the results in an interactive dashboard.
6. Make the numbers **verifiable**: one KPI definition, checked by scripts and tests.
7. Document honestly what was tested and what was not.

## Key Features

All features below exist in the repository today.

| Area | Implemented feature |
| :--- | :--- |
| Database | Six tables with primary keys, foreign keys, value checks, and a composite foreign key that forces every ticket to use the SLA of its own priority |
| Data | 500-ticket synthetic dataset, a merged analysis file (`cleaned_itsm_data.csv`), a script that applies the SLA rule, a migration script for existing databases |
| SQL | Schema, data-loading and migration scripts; eight KPI-validation queries and 24 analytical queries (Q01–Q24) |
| Python | 20-section notebook: 29 data-quality checks, missing-value and duplicate analysis, checked merge, 12 charts, insights and recommendations, built-in self-checks |
| Flask | KPI cards, new-ticket form, status update, recent-tickets table, server-side validation, parameterised SQL, duplicate-submission guard, form token (CSRF), friendly database-error page, settings from environment variables |
| Dashboard | 5 pages, 3 global filters, 14 charts, a heatmap, KPI cards that recalculate with the filters, one sortable technician table |
| Quality | 97 automated tests, a KPI consistency checker, a notebook validator, 10 manual test cases and 3 logged defects (older records, see [Testing](#testing-and-validation-summary)) |
| Documentation | Schema, data dictionary, SLA rules, setup guide, testing summary, test and validation reports, changelog |

Ideas that are **not** implemented are listed separately under [Future Enhancements](#future-enhancements).

## Technology Stack

| Layer | Technologies |
| :--- | :--- |
| Database | MySQL (written for 8.0; scripts executed on MariaDB 10.11), MySQL Workbench |
| Analysis | Python 3, pandas, NumPy, Matplotlib, Seaborn, Jupyter Notebook |
| Web application | Flask 3.1.3, mysql-connector-python 26.10.0, python-dotenv, HTML / CSS / JavaScript |
| Dashboard | HTML, JavaScript, Chart.js 4.4.1, Tailwind CSS (CDN), GitHub Pages |
| Testing | pytest, manual test cases (Excel), Python validation scripts |
| Tools | VS Code, Git, GitHub |

## System Architecture

```mermaid
flowchart LR
    CSV[("database/*.csv<br/>6 source tables<br/>+ cleaned_itsm_data.csv")]
    SQL["sql/ scripts<br/>01 schema, 02 load"]
    DB[("MySQL database<br/>itsm_db")]
    APP["Flask app<br/>app/"]
    NB["Jupyter notebook<br/>python_analysis/"]
    BUILD["scripts/<br/>build_dashboard_data.py"]
    DASH["Static dashboard<br/>powerbi/interactive_dashboard.html"]
    CHECK["scripts/validate_*.py<br/>tests/"]

    CSV --> SQL --> DB
    DB <--> APP
    CSV --> NB
    CSV --> BUILD --> DASH
    CSV -.-> CHECK
    DB -.-> CHECK
    DASH -.-> CHECK
    NB -.-> CHECK
```

How the parts relate:

* The **CSV files are the source data**. The SQL scripts load them into MySQL; the notebook reads them; a script copies them into the dashboard file.
* The **Flask app** reads and writes MySQL only.
* The **dashboard is static**: it contains a snapshot of the 500 tickets and never connects to MySQL or Flask. Tickets created in the Flask app therefore do **not** appear in the dashboard or the notebook unless the CSV files are regenerated.
* Dotted lines are checks: they compare the numbers of the different parts.

## Database Schema Overview

```mermaid
erDiagram
    departments ||--o{ employees : has
    employees   ||--o{ tickets   : raises
    technicians ||--o{ tickets   : handles
    categories  ||--o{ tickets   : classifies
    sla         ||--o{ tickets   : "sets target for"
```

| Table | Rows | Purpose |
| :--- | :---: | :--- |
| `departments` | 8 | Company departments |
| `employees` | 100 | People who raise tickets |
| `technicians` | 8 | IT staff who handle tickets |
| `categories` | 8 | Type of problem (Hardware, Software, Network, ...) |
| `sla` | 4 | Hours allowed per priority: Critical 4, High 8, Medium 24, Low 48 |
| `tickets` | 500 | Support requests |

Rules enforced by the database: unique ids and e-mails, foreign keys on every link, allowed values for status and priority, rating between 1 and 5, `resolved_at` not before `created_at`, and **a ticket's `(sla_id, priority)` must match a row of `sla`**. Full diagram and constraints: [`documentation/database_schema.md`](documentation/database_schema.md). Column details: [`documentation/data_dictionary.md`](documentation/data_dictionary.md).

## Dataset Description

* **Size:** 500 tickets, 100 employees, 8 departments, 8 technicians, 8 categories, 4 SLA records.
* **Period:** tickets created from 1 January to 31 December 2025.
* **Status:** 200 tickets are completed (`Resolved` or `Closed`); 300 are pending (`Open`, `Pending` or `In Progress`). Missing `resolved_at` and `satisfaction_rating` values belong to the pending tickets, which is expected.
* **Origin:** synthetic. Names, e-mails, subjects and descriptions are placeholders.

Patterns of the synthetic data that matter when reading the results (checked against the files):

* Each **technician handles one category and one priority** (two technicians per priority).
* Each **department raises tickets of one priority only** and uses only two categories.
* Every employee raised exactly 5 tickets; every status holds 100 tickets; every priority holds 125.
* CSAT ratings are only 3, 4 or 5; technician "specialization" labels do not match the categories handled.

Consequence: groups are strongly entangled, so differences between technicians, departments, categories and priorities must be read as **descriptions of this dataset**, not as proof of better or worse performance (see [Key KPIs and Business Insights](#key-kpis-and-business-insights)).

## SQL Analysis Capabilities

The project includes database schema, data-loading, SLA-correction, KPI-validation and 24 additional analytical SQL queries.

| Script / File | What it does |
| --- | --- |
| `sql/01_create_schema.sql` | Creates `itsm_db` and six tables with database constraints. |
| `sql/02_load_data.sql` | Loads the six source CSV files into an empty database. |
| `sql/03_fix_sla_mapping.sql` | Repairs SLA IDs in an existing database with the old incorrect mapping. |
| `sql/04_kpi_validation.sql` | Eight validation queries (V01–V08) covering KPIs, SLA integrity, compliance, priority, technicians, departments and resolution time. |
| `sql/analysis/01_ticket_volume_trends.sql` | Q01–Q05: monthly and weekday ticket trends, running totals and month-over-month growth. |
| `sql/analysis/02_department_category_priority.sql` | Q06–Q10: department, category, priority, employee and status analysis. |
| `sql/analysis/03_technician_performance.sql` | Q11–Q15: technician workload, completion, CSAT, backlog and priority distribution. |
| `sql/analysis/04_sla_analysis.sql` | Q16–Q20: excess SLA hours, monthly breaches, resolution-time buckets, open-ticket risk and category breaches. |
| `sql/analysis/05_management_kpis.sql` | Q21–Q24: unresolved backlog, high/critical ticket details, CSAT distribution and department workload. |

The 24 analytical queries (Q01–Q24) were newly authored because the original query set was not present in the uploaded project. All 24 were executed successfully in MySQL Workbench against the local `itsm_db` database.

The eight KPI validation queries (V01–V08) are a separate set. The documented SQL compatibility testing was performed on MariaDB 10.11; MySQL 8.0 has not yet been independently verified.

## Python EDA and Analysis

`python_analysis/ITSM_Data_Analysis.ipynb` is a fully explained notebook (67 cells, 20 sections, 12 charts) that **only reads** the CSV files:

1. loads the six tables and checks row counts;
2. runs **29 data-quality checks** (keys, links between tables, allowed values, dates, SLA mapping), analyses missing values and duplicates;
3. cleans the data, merges the six tables with checked joins and confirms the result equals `cleaned_itsm_data.csv`;
4. explores status, priority, department, category, technician, monthly trend, SLA compliance and CSAT;
5. ends with computed insights, recommendations, and a final self-check.

`python scripts/validate_notebook.py` runs it in a fresh kernel and checks for errors, warnings, charts and KPI agreement ([report](documentation/notebook_validation_report.md)).

## Flask Application Functionality

| Feature | Detail |
| :--- | :--- |
| Dashboard page (`GET /`) | KPI cards (total, completed, pending, completion %, average CSAT, critical), the 15 most recent tickets, the new-ticket form |
| Create ticket (`POST /add_ticket`) | Employee, technician, category, priority, subject, description. The SLA id is looked up from the `sla` table by priority; status starts as `Open` |
| Update status (`POST /update_status/<id>`) | Open, Pending, In Progress, Resolved or Closed. Resolving stores `resolved_at`; re-opening clears it; Resolved → Closed keeps the original time |
| Validation | Server-side checks of every field; the chosen ids must exist; form values are kept after an error |
| Duplicate guard | Identical ticket (same employee, category, priority, subject) within 5 minutes is refused |
| Security basics | Settings from environment variables (no password in the code), parameterised SQL, form token (CSRF), request size limit, debug off by default |
| Errors | Friendly pages instead of stack traces, including a 503 page when MySQL is unavailable |

**Not implemented in the application:** user login or roles, editing or deleting tickets, entering CSAT ratings, search or filtering, charts, SLA countdowns. It runs on Flask's development server and is intended for local use. Setup details: [`documentation/setup_guide.md`](documentation/setup_guide.md).

## Interactive Dashboard

`powerbi/interactive_dashboard.html` is a single HTML file (the folder name is historical: **it is not a Power BI report and the repository contains no `.pbix` file**).

| Page | Contents |
| :--- | :--- |
| Executive Overview | Six KPI cards; Monthly Ticket Volume vs Completed; Ticket Distribution by Status; Completion % by Department; three generated insight boxes |
| Ticket Analysis | Tickets by Category; Monthly Tickets by Priority; Avg Resolution Hours by Category |
| Technician Performance | Completed Tickets by Technician; Avg CSAT by Technician; Resolution Hours vs CSAT bubble chart; sortable technician table |
| SLA Monitoring | SLA Compliance, Total SLA Breaches, Avg Resolution cards; SLA Breaches by Technician; Monthly SLA Compliance %; Priority: Avg Resolution vs SLA Target Hours |
| Department Analysis | Total Tickets and Completion % by Department; Department × Category heatmap; Department Summary table |

Month, Department and Priority filters (and a *Reset Filters* button) apply to every page and recalculate the KPI cards and charts.

Things to know:

* The data is an **embedded snapshot** of `cleaned_itsm_data.csv` (rebuilt with `scripts/build_dashboard_data.py`); there is no live connection.
* Chart.js, Tailwind CSS and Google Fonts are loaded from the internet, so the page needs an internet connection.
* Because each department raises tickets of a single priority, most Department + Priority filter combinations are empty. The dashboard then shows `n/a` instead of misleading zeros.
* The technician charts (breaches, CSAT, resolution time) are affected by the single-priority-per-technician pattern described above.
* SLA compliance and breaches are calculated on completed tickets only.
* A simulated-browser test checked the KPI cards against pandas for every filter combination; real browsers and phone screens were not tested (see [Testing](#testing-and-validation-summary)).

<!-- Dashboard screenshots are not shown because the earlier images displayed outdated, pre-correction numbers.
     Save new screenshots as documentation/screenshots/ticket_analysis.png and sla_monitoring.png, then uncomment:
![Ticket Analysis](documentation/screenshots/ticket_analysis.png)
![SLA Monitoring](documentation/screenshots/sla_monitoring.png)
-->

## Key KPIs and Business Insights

**How the KPIs are defined** (the same everywhere: SQL, Python, Flask, dashboard)

| KPI | Value | Definition |
| :--- | :---: | :--- |
| Total tickets | 500 | All tickets |
| Completed / pending | 200 / 300 | Completed = `Resolved` or `Closed`; pending = `Open`, `Pending`, `In Progress` |
| Completion rate | 40.00 % | Completed ÷ total |
| Critical tickets | 125 | Tickets with priority Critical |
| Average CSAT | 4.00 / 5 | Mean of existing ratings (empty ratings are ignored) |
| Average resolution time | 48.24 hours | Mean time from created to resolved, completed tickets |
| SLA breaches | 155 | Completed tickets resolved later than the target of their own priority (4 / 8 / 24 / 48 hours) |
| SLA compliance | 22.50 % | (200 − 155) ÷ 200. Pending tickets are not judged, never counted as compliant |

**Insights from this dataset**

* **Backlog:** 300 of 500 tickets (60 %) are unresolved, including **75 Critical** tickets.
* **SLA compliance is low:** 22.50 % overall. By priority: Critical 4 %, High 8 %, Medium 26 %, Low 52 %.
* **Resolution time is almost the same for every priority:** Critical 46.84, High 51.12, Medium 47.72, Low 47.28 hours on average, so Critical tickets are not resolved faster than Low ones. (Each priority is handled by dedicated technicians and departments, so this cannot be turned into a statement about cause.)
* **Departments:** completion ranges from 33.33 % (Customer Support) to 46.15 % (Information Technology), on 60–65 tickets each.
* **Categories:** average resolution time ranges from 45.24 hours (Printer) to 52.48 hours (Hardware).
* **Demand is steady:** between 38 and 44 new tickets every month.
* **Customer satisfaction:** average 4.00 (ratings 3, 4 or 5), unrelated to resolution time (correlation about 0.03).

> **Technician breach counts cannot show who performs better.** Every technician handles tickets of only one priority, and therefore one SLA target: Anitha P and Divya Raj only Critical (4 h), Arun Kumar and Karthik S only High (8 h), Meena R and Priya Sharma only Medium (24 h), Rahul Verma and Vijay Kumar only Low (48 h). Divya Raj has the most breaches (25 of 25 completed tickets), but applying each priority's overall breach rate to each technician's tickets predicts every technician's breach count to within one ticket. Technician CSAT and resolution-time comparisons carry the same limitation. Details and table: [`documentation/sla_rules_and_correction.md`](documentation/sla_rules_and_correction.md).

## Installation and Setup

**You need:** Python 3, a MySQL server (written for 8.0; tested on MariaDB 10.11), the `mysql` client, Git, and a browser with internet access for the dashboard.

```bash
# 1. Get the code and install the Python packages
git clone https://github.com/sri-harin/ITSM-Business-Intelligence.git
cd ITSM-Business-Intelligence
python -m venv .venv
.venv\Scripts\activate            # Windows. macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

# 2. Create and fill the database (run from the project root)
mysql --local-infile=1 -u root -p < sql/01_create_schema.sql
mysql --local-infile=1 -u root -p < sql/02_load_data.sql
#   PowerShell does not support "<". Use instead:
#   mysql --local-infile=1 -u root -p -e "source sql/01_create_schema.sql"
#   mysql --local-infile=1 -u root -p -e "source sql/02_load_data.sql"
#   Expected row counts at the end: 8, 100, 8, 8, 4, 500

# 3. Create your private settings file and enter your MySQL password and a SECRET_KEY
copy .env.example .env            # macOS/Linux: cp .env.example .env
```

The password is never stored in the code; `.env` is excluded from Git. All settings, a least-privilege MySQL account, and troubleshooting: [`documentation/setup_guide.md`](documentation/setup_guide.md).

## How to Run the Project

```bash
python app/app.py                                              # Flask app -> http://127.0.0.1:5000
jupyter notebook python_analysis/ITSM_Data_Analysis.ipynb      # then Kernel -> Restart & Run All
# Dashboard: open powerbi/interactive_dashboard.html in a browser (or use the live link above)
```

Checks (set `DB_PASSWORD` first to include MySQL in the comparisons; `pip install -r requirements-dev.txt` once for pytest):

```bash
python -m pytest tests -q                 # 97 automated Flask tests (scratch database itsm_test)
python scripts/validate_kpis.py           # same KPIs in raw CSVs, cleaned CSV, dashboard (+ MySQL)
python scripts/validate_notebook.py       # runs the notebook in a fresh kernel and checks it
```

## Project Folder Structure

```text
ITSM_Business_Intelligence/
├── app/                              # Flask application
│   ├── app.py                        # routes (dashboard page, add ticket, update status)
│   ├── config.py                     # settings from environment variables
│   ├── db.py                         # MySQL connection and connection errors
│   ├── repository.py                 # all SQL statements (parameterised)
│   ├── validation.py                 # input checks
│   └── templates/
│       ├── index.html                # dashboard page of the app
│       └── error.html                # friendly error page
├── database/                         # six source CSV tables + cleaned_itsm_data.csv
│   ├── categories.csv
│   ├── cleaned_itsm_data.csv
│   ├── departments.csv
│   ├── employees.csv
│   ├── sla.csv
│   ├── technicians.csv
│   └── tickets.csv
├── documentation/
│   ├── data_dictionary.md
│   ├── database_schema.md
│   ├── flask_step2_test_report.md
│   ├── notebook_validation_report.md
│   ├── setup_guide.md
│   ├── sla_rules_and_correction.md
│   ├── testing_summary.md
│   └── screenshots/                  # older images with outdated numbers (not used in this README)
│       ├── sla_monitoring.png
│       └── ticket_analysis.png
├── powerbi/
│   └── interactive_dashboard.html    # HTML / Chart.js dashboard (no .pbix file)
├── python_analysis/
│   └── ITSM_Data_Analysis.ipynb
├── scripts/
│   ├── apply_sla_correction.py       # applies the SLA rule, rebuilds cleaned_itsm_data.csv
│   ├── build_dashboard_data.py       # embeds the cleaned data in the dashboard
│   ├── validate_kpis.py              # KPI consistency across all layers
│   └── validate_notebook.py          # fresh-kernel run and checks of the notebook
├── sql/
│   ├── 01_create_schema.sql
│   ├── 02_load_data.sql
│   ├── 03_fix_sla_mapping.sql
│   ├── 04_kpi_validation.sql
│   └── analysis/
│       └── README.md                 # placeholder for the 24 analytical queries
├── testing/
│   ├── bug_reports.xlsx              # manual defect log
│   └── test_cases.xlsx               # manual test cases
├── tests/                            # automated pytest tests for the Flask app
│   ├── conftest.py
│   ├── test_flask_app.py
│   └── test_validation.py
├── .env.example                      # template for your private .env file
├── .gitignore
├── CHANGELOG.md
├── README.md
├── requirements-dev.txt
└── requirements.txt
```

## Testing and Validation Summary

| Layer | Result | Environment |
| :--- | :--- | :--- |
| Automated Flask tests (97) | All passed | MariaDB 10.11, Python 3.12 |
| SQL scripts | Fresh build, rejection of the old wrong SLA data and migration all worked | MariaDB 10.11 |
| KPI consistency script | Raw CSVs, cleaned CSV, dashboard data and MySQL agree on 21 KPIs | MariaDB 10.11 |
| Notebook validation | 9 of 9 checks (10 of 10 with MySQL); also passed on pandas 2.3.3 | Python 3.12, MariaDB 10.11 |
| Notebook, author's own run | Executed locally on Python 3.14.2 (reported by the author, not independently verified) | Author's computer |
| Dashboard logic | KPI cards matched pandas for 585 filter combinations on 5 pages in a simulated browser (one-off test, not stored in the repository) | Simulated browser |
| Manual test cases | 10 recorded as passed; **not re-run** after the application changed, two are outdated | Author's computer |

**MySQL 8.0 validation has not been performed.** No code-coverage percentage is claimed. Full details, outdated manual records and untested areas: [`documentation/testing_summary.md`](documentation/testing_summary.md).

## Known Limitations

* **Synthetic, highly regular data:** technician, department, category and priority are entangled (see [Dataset Description](#dataset-description)); group comparisons cannot establish performance or cause.
* **MySQL 8.0 not validated:** automated tests and SQL scripts were executed on MariaDB 10.11 only.
* **No Power BI report:** the repository contains an HTML dashboard, no `.pbix` file.
* **Dashboard:** static snapshot (no live data), needs internet access for its libraries, not tested in real browsers or on phones; screenshots are not yet included; the older images in `documentation/screenshots/` show outdated numbers.
* **The 24 original analytical SQL queries are missing** from the repository.
* **Flask app:** demonstration level: no authentication, development server, duplicate protection works inside one process, CSAT cannot be entered, tickets created in the app do not reach the dashboard or notebook automatically.
* **SLA measure:** simple calendar time from creation to resolution; pending tickets are not judged because the data has no "as of" date, so overdue open tickets are not counted as breaches.
* **Manual QA records are outdated** (TC-09, TC-10 and the three bug records describe earlier behaviour) and the workbooks have not been updated.
* **Notebook commentary:** the technician remarks in notebook sections 15, 17 and 19 predate the single-priority-per-technician finding; read them with the caveat above.
* The live GitHub Pages link was not checked when this documentation was written.
* No `LICENSE` file has been added yet.

## Future Enhancements

These are ideas only. **None of them is implemented.**

* Add the 24 analytical SQL queries to `sql/analysis/` and document each one.
* Run the automated tests and notebook on MySQL 8.0, and on Windows.
* Generate a more realistic synthetic dataset (mixed priorities per technician and department) so that technician comparisons become meaningful.
* Update and extend the manual test workbooks; add browser-based UI tests.
* Take new dashboard screenshots; add an offline copy of the dashboard libraries.
* Application: login and roles, ticket editing, CSAT entry, search and filters, technician assignment rules, overdue-ticket warnings with an "as of" date.
* Continuous integration (for example GitHub Actions) that runs the tests on every push.
* A Power BI version of the dashboard, only if one is actually built.
* Choose and add a software licence.



## Author

| Field | Details |
| :--- | :--- |
| **Name** | Sriharini Chitrarasu |
| **GitHub** | [@sri-harin](https://github.com/sri-harin) |
| **LinkedIn** | [Sriharini Chitrarasu](https://www.linkedin.com/in/sri-harini-a3261a2a3/) |
| **Email** | sriharinichitrarasu@gmail.com |
| **Degree** | B.E. Computer Science and Engineering |
| **College** | King's College of Engineering, Tamil Nadu |
| **Expected Graduation** | 2027 |

*Built as a portfolio project demonstrating skills in data analytics, business intelligence, SQL, Python and web application development.*