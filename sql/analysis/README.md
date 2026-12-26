# SQL Analysis – 24 Analytical Queries

This folder contains **24 analytical SQL queries** developed for the Enterprise IT Service Management (ITSM) & Business Intelligence project.

The original 24 queries were not available in the uploaded project. Therefore, this set was newly authored to cover important ITSM business questions and analytical requirements.

All 24 queries have been executed successfully in MySQL Workbench against the `itsm_db` database.

## SQL Files and Query Coverage

| File | Queries | Section | Business Purpose |
|---|---|---|---|
| `01_ticket_volume_trends.sql` | Q01–Q05 | Ticket Volume Trends | Monthly ticket trends, priority trends, running totals, month-over-month growth and weekday distribution |
| `02_department_category_priority.sql` | Q06–Q10 | Department, Category & Priority | Department workload, category distribution, priority analysis, employee ticket volume and status distribution |
| `03_technician_performance.sql` | Q11–Q15 | Technician Performance | Technician workload ranking, completion rates, CSAT, backlog and priority distribution |
| `04_sla_analysis.sql` | Q16–Q20 | SLA Analysis | Excess SLA hours, monthly breaches, resolution-time buckets, open-ticket SLA risk and category-level breaches |
| `05_management_kpis.sql` | Q21–Q24 | Management KPIs | Unresolved backlog, critical/high-priority tickets, CSAT distribution and department workload |

## Technical Concepts Covered

- Aggregate functions: `COUNT()`, `SUM()`, `AVG()`
- Grouping and filtering: `GROUP BY`, `HAVING`, `WHERE`
- Sorting and ranking: `ORDER BY`, `RANK()`, `DENSE_RANK()`
- Conditional logic: `CASE WHEN`
- Date functions and monthly analysis
- Common Table Expressions (CTEs)
- Window functions and running totals
- Subqueries
- SLA performance analysis
- Business KPI reporting

## Database Requirements

- Database: `itsm_db`
- Tables: `tickets`, `employees`, `departments`, `technicians`, `categories`, `sla`
- SQL environment: MySQL Workbench
- Original dataset: 500 synthetic IT support tickets

**Note:** One additional test ticket was created during Flask application testing. The current local database therefore contains 501 tickets.

## Execution Status

| Validation | Status |
|---|---|
| Q01–Q05 | Passed |
| Q06–Q10 | Passed |
| Q11–Q15 | Passed |
| Q16–Q20 | Passed |
| Q21–Q24 | Passed |
| Total analytical queries | 24/24 executed successfully |

## Important Notes

- The analytical queries were newly developed because the original 24-query set was missing from the uploaded project.
- Query results depend on the current database records.
- The open-ticket SLA risk query uses the current date and time, so its results may change.
- The additional test ticket may affect some query results.
- The 8 queries in `../04_kpi_validation.sql` are separate validation queries and are not included in these 24 analytical queries.