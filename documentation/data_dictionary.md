# Data Dictionary

Describes every column of the six source tables in [`database/`](../database) and of the merged file `database/cleaned_itsm_data.csv`. Types are those used by the database schema ([`sql/01_create_schema.sql`](../sql/01_create_schema.sql)); the CSV files themselves are plain text.

> **The data is synthetic** (generated for this portfolio project). Section 5 lists patterns in the data that a real dataset would not have. Read it before comparing groups.

## 1. Source tables

### `tickets.csv` — 500 rows, one per support request

| Column | Type | Description | Notes |
| :--- | :--- | :--- | :--- |
| `ticket_id` | INT, primary key | Unique ticket number | 1–500 |
| `employee_id` | INT, foreign key → `employees` | Employee who raised the ticket | Every employee raised exactly 5 tickets |
| `technician_id` | INT, foreign key → `technicians` | Technician assigned to the ticket | |
| `category_id` | INT, foreign key → `categories` | Type of problem | |
| `sla_id` | INT, foreign key → `sla` | SLA rule that applies | Always the SLA row of the ticket's own `priority` (see section 4) |
| `subject` | VARCHAR(200) | Short title | Placeholder text such as `IT Support Issue 1`; all 500 are different |
| `description` | TEXT | Longer text | Template text containing the ticket number; all 500 are different |
| `priority` | ENUM | `Critical`, `High`, `Medium`, `Low` | 125 tickets each |
| `status` | ENUM | `Open`, `Pending`, `In Progress`, `Resolved`, `Closed` | 100 tickets each. **Completed** = `Resolved` or `Closed`; **pending** = the other three |
| `created_at` | DATETIME | When the ticket was raised | 2025-01-01 13:00 to 2025-12-31 14:00 |
| `resolved_at` | DATETIME, may be empty | When it was solved | Written as the text `NULL` in the CSV. Filled only for the 200 completed tickets; 2 of them were resolved in January 2026 |
| `satisfaction_rating` | TINYINT 1–5, may be empty | CSAT score from the employee | Filled only for completed tickets. Values present: 3, 4, 5 |

### `employees.csv` — 100 rows

| Column | Type | Description | Notes |
| :--- | :--- | :--- | :--- |
| `employee_id` | INT, primary key | Unique id | 1–100 |
| `employee_name` | VARCHAR(100) | Name | Placeholders: `Employee 001` … `Employee 100` |
| `email` | VARCHAR(150), unique | E-mail | Fictional addresses (`employeeN@company.com`) |
| `department_id` | INT, foreign key → `departments` | Employee's department | 12 or 13 employees per department |
| `joining_date` | DATE | Date joined | 2022-01-03 to 2025-12-16 |

### `departments.csv` — 8 rows

`department_id` (INT, primary key) and `department_name` (VARCHAR(100), unique): Human Resources, Finance, Information Technology, Marketing, Sales, Operations, Customer Support, Research and Development.

### `technicians.csv` — 8 rows

| Column | Type | Description |
| :--- | :--- | :--- |
| `technician_id` | INT, primary key | Unique id |
| `technician_name` | VARCHAR(100) | Arun Kumar, Priya Sharma, Rahul Verma, Divya Raj, Karthik S, Meena R, Vijay Kumar, Anitha P |
| `email` | VARCHAR(150), unique | E-mail |
| `specialization` | VARCHAR(100) | Descriptive label (Network, Hardware, Software, Database or Security Support). **It is not used by any calculation** and does not match the categories the technician actually handles in the ticket data |

### `categories.csv` — 8 rows

`category_id` (INT, primary key) and `category_name` (VARCHAR(100), unique): Hardware, Software, Network, Email, Security, Printer, Database, Access Management.

### `sla.csv` — 4 rows (the single source of truth for SLA targets)

| `sla_id` | `priority` | `resolution_hours` |
| :---: | :--- | :---: |
| 1 | Critical | 4 |
| 2 | High | 8 |
| 3 | Medium | 24 |
| 4 | Low | 48 |

## 2. Merged file `cleaned_itsm_data.csv` — 500 rows × 20 columns

Built by joining the six tables (`scripts/apply_sla_correction.py`; the notebook rebuilds the same table and checks it is identical). It contains the 12 `tickets` columns plus:

| Column | Origin | Meaning |
| :--- | :--- | :--- |
| `resolution_hours` | calculated | Hours from `created_at` to `resolved_at`; **empty for unresolved tickets**. Observed range for completed tickets: 1 to 96 hours |
| `month` | calculated | Month the ticket was **created**, as `YYYY-MM` (for example `2025-03`) |
| `department_id`, `department_name` | `employees` → `departments` | Department of the employee who raised the ticket |
| `category_name` | `categories` | Name of the category |
| `technician_name` | `technicians` | Name of the technician |
| `sla_target_hours` | `sla.resolution_hours` | Target for the ticket's priority (4 / 8 / 24 / 48) |
| `sla_breached` | calculated | `1` if `resolution_hours` is greater than `sla_target_hours`, otherwise `0`. **For unresolved tickets it is `0`, which means "not judged yet", not "within SLA".** Compliance is therefore always calculated on completed tickets only |

## 3. KPI definitions used everywhere (SQL, Python, Flask, dashboard)

| KPI | Definition | Value |
| :--- | :--- | :---: |
| Total tickets | All rows of `tickets` | 500 |
| Completed tickets | `status` is `Resolved` or `Closed` | 200 |
| Pending tickets | `status` is `Open`, `Pending` or `In Progress` | 300 |
| Completion rate | Completed ÷ total | 40.00 % |
| Critical tickets | `priority = 'Critical'` | 125 |
| Average CSAT | Mean of non-empty `satisfaction_rating` (empty ratings are ignored, not counted as 0) | 4.00 / 5 |
| Average resolution time | Mean `resolution_hours` of completed tickets | 48.24 hours |
| SLA breach | Completed ticket with `resolution_hours` > the target of its own priority | 155 tickets |
| SLA compliance | (Completed − breaches) ÷ completed | 22.50 % |

## 4. Relationships

* `employees.department_id` → `departments`; `tickets.employee_id`, `technician_id`, `category_id` → their tables.
* `tickets.(sla_id, priority)` → `sla.(sla_id, priority)`: the database refuses a ticket whose SLA belongs to a different priority. See [`sla_rules_and_correction.md`](sla_rules_and_correction.md) for the correction that made all 500 tickets follow this rule.
* Diagram and constraints: [`database_schema.md`](database_schema.md).

## 5. Patterns of the synthetic data (verified against the CSV files)

These patterns are important when interpreting any comparison between groups:

| Pattern | Consequence |
| :--- | :--- |
| Each **technician handles exactly one category and one priority** (two technicians per priority) | A technician's SLA breach count mostly reflects the SLA target of their priority, so it cannot show who performs better |
| Each **department raises tickets of exactly one priority** (two departments per priority) | Department comparisons are partly priority comparisons; most Department × Priority filter combinations on the dashboard are empty |
| Each department raises tickets in **only two categories** (about 60 % / 40 %) | Department and category results are linked |
| Every employee raised exactly 5 tickets; every status holds 100 tickets; every priority holds 125 | Counts are unusually even |
| Ratings are only 3, 4 and 5 (67 / 67 / 66) and are unrelated to resolution time (correlation about 0.03) | CSAT cannot explain performance in this data |
| Resolution hours spread roughly evenly from 1 to 96 | Not what real support data looks like |

Technician, category and priority for each technician (for reference):

| Technician | Category handled | Priority handled | SLA target |
| :--- | :--- | :--- | :---: |
| Anitha P | Access Management | Critical | 4 h |
| Divya Raj | Email | Critical | 4 h |
| Arun Kumar | Hardware | High | 8 h |
| Karthik S | Security | High | 8 h |
| Meena R | Printer | Medium | 24 h |
| Priya Sharma | Software | Medium | 24 h |
| Rahul Verma | Network | Low | 48 h |
| Vijay Kumar | Database | Low | 48 h |
