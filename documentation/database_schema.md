# Database Schema — `itsm_db`

Six relational tables. The DDL is in [`sql/01_create_schema.sql`](../sql/01_create_schema.sql); the data is loaded from the CSV files in [`database/`](../database) by [`sql/02_load_data.sql`](../sql/02_load_data.sql).

> The schema file was reconstructed from the CSV headers and the SQL used in `app/app.py`. If you built your original database in MySQL Workbench, compare it with `SHOW CREATE TABLE <table>;`.

> **Tested on:** the scripts were executed on MariaDB 10.11 (MySQL-compatible). They were written for MySQL 8.0 but have **not** been run on MySQL 8.0.

## Entity relationship diagram

```mermaid
erDiagram
    departments ||--o{ employees : "has"
    employees   ||--o{ tickets   : "raises"
    technicians ||--o{ tickets   : "handles"
    categories  ||--o{ tickets   : "classifies"
    sla         ||--o{ tickets   : "sets target for"

    departments { int department_id PK  varchar department_name }
    employees   { int employee_id PK  varchar employee_name  varchar email  int department_id FK  date joining_date }
    technicians { int technician_id PK  varchar technician_name  varchar email  varchar specialization }
    categories  { int category_id PK  varchar category_name }
    sla         { int sla_id PK  enum priority  int resolution_hours }
    tickets     { int ticket_id PK  int employee_id FK  int technician_id FK  int category_id FK  int sla_id FK  varchar subject  text description  enum priority  enum status  datetime created_at  datetime resolved_at  tinyint satisfaction_rating }
```

## Tables

| Table | Rows | Purpose | Key columns |
| :--- | :---: | :--- | :--- |
| `departments` | 8 | Company departments | `department_id` (PK), `department_name` (unique) |
| `employees` | 100 | People who raise tickets | `employee_id` (PK), `department_id` (FK) |
| `technicians` | 8 | IT staff who resolve tickets | `technician_id` (PK), `specialization` |
| `categories` | 8 | Type of IT issue (Hardware, Software, Network, ...) | `category_id` (PK) |
| `sla` | 4 | Resolution-time target per priority | `sla_id` (PK), `priority` (unique), `resolution_hours` |
| `tickets` | 500 | One row per support request | `ticket_id` (PK) + four foreign keys |

## Business rules the database enforces

| Rule | How |
| :--- | :--- |
| A ticket's SLA must belong to the ticket's priority | Composite foreign key `tickets(sla_id, priority) -> sla(sla_id, priority)` |
| Satisfaction rating is 1–5 or empty | `CHECK` constraint |
| A ticket cannot be resolved before it was created | `CHECK` constraint |
| Status and priority only take the allowed values | `ENUM` columns |
| Completed ticket = status `Resolved` or `Closed` | Convention used by every KPI in the project |

`resolved_at` and `satisfaction_rating` are `NULL` for the 300 tickets that are still `Open`, `Pending` or `In Progress`.

## SLA rule (single source of truth)

| sla_id | priority | target (hours) |
| :---: | :--- | :---: |
| 1 | Critical | 4 |
| 2 | High | 8 |
| 3 | Medium | 24 |
| 4 | Low | 48 |

See [`sla_rules_and_correction.md`](sla_rules_and_correction.md) for how breaches and compliance are calculated and for the correction made to the original data.

## See also

* [`data_dictionary.md`](data_dictionary.md) — every column, the merged `cleaned_itsm_data.csv`, KPI definitions and the patterns of the synthetic data.
* [`setup_guide.md`](setup_guide.md) — how to create this database and run the application.
