# sql/analysis/ — your 24 analytical queries

This folder is intentionally **empty of queries for now**. The original 24 queries were not present in the
uploaded project, and nothing here is invented on the author's behalf.

When you add them, use one file per logical section, for example:

| File | Section |
| :--- | :--- |
| `01_ticket_volume_trends.sql` | Ticket counts by month, running totals |
| `02_department_category_priority.sql` | Breakdowns by department, category, priority |
| `03_technician_performance.sql` | Ranking (`RANK()`, `DENSE_RANK()`), CSAT |
| `04_sla_analysis.sql` | Breaches and compliance (see SLA rules in `../04_kpi_validation.sql`) |
| `05_management_kpis.sql` | Executive KPI report |

Start each query with a comment block: **Query number, Business question, Expected output.**
