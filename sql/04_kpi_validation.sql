-- =====================================================================
-- 04_kpi_validation.sql
-- Helper queries written to VALIDATE KPIs against the Python/dashboard numbers.
-- These are NOT your original 24 analysis queries (those go in sql/analysis/).
--
-- SLA RULES (same everywhere: MySQL, Python, Flask, dashboard)
--   target hours  = sla.resolution_hours for the ticket's priority (Critical 4, High 8, Medium 24, Low 48)
--   resolved hrs  = resolved_at - created_at   (only Resolved/Closed tickets have it)
--   breached      = resolved hrs > target hours
--   compliance %  = 100 - breaches / completed tickets * 100   (open tickets cannot be judged yet)
-- =====================================================================
USE itsm_db;

-- V01  Business question: what are the headline ticket KPIs?
-- Expected: 500 | 200 | 300 | 40.00 | 4.00 | 125
SELECT COUNT(*) AS total_tickets,
       SUM(status IN ('Resolved','Closed'))     AS completed_tickets,
       SUM(status NOT IN ('Resolved','Closed')) AS pending_tickets,
       ROUND(100 * SUM(status IN ('Resolved','Closed')) / COUNT(*), 2) AS completion_pct,
       ROUND(AVG(satisfaction_rating), 2)       AS avg_csat,
       SUM(priority = 'Critical')               AS critical_tickets
FROM tickets;

-- V02  Is the SLA rule respected by every ticket?  Expected: 0
SELECT COUNT(*) AS tickets_whose_sla_priority_differs
FROM tickets t JOIN sla s ON s.sla_id = t.sla_id
WHERE s.priority <> t.priority;

-- V03  Business question: overall SLA compliance.   Expected: 200 | 155 | 22.50
WITH resolved AS (
  SELECT t.*, s.resolution_hours AS target_hours,
         TIMESTAMPDIFF(SECOND, t.created_at, t.resolved_at) / 3600 AS hrs
  FROM tickets t JOIN sla s ON s.sla_id = t.sla_id
  WHERE t.status IN ('Resolved','Closed')
)
SELECT COUNT(*) AS completed_tickets,
       SUM(hrs > target_hours) AS sla_breaches,
       ROUND(100 - 100 * SUM(hrs > target_hours) / COUNT(*), 2) AS sla_compliance_pct
FROM resolved;

-- V04  SLA by priority (breaches vs target hours)
WITH resolved AS (
  SELECT t.priority, s.resolution_hours AS target_hours,
         TIMESTAMPDIFF(SECOND, t.created_at, t.resolved_at) / 3600 AS hrs
  FROM tickets t JOIN sla s ON s.sla_id = t.sla_id
  WHERE t.status IN ('Resolved','Closed')
)
SELECT priority, MAX(target_hours) AS target_hours, COUNT(*) AS completed,
       ROUND(AVG(hrs), 2) AS avg_resolution_hrs, SUM(hrs > target_hours) AS breaches,
       ROUND(100 - 100 * SUM(hrs > target_hours) / COUNT(*), 2) AS compliance_pct
FROM resolved
GROUP BY priority
ORDER BY FIELD(priority, 'Critical', 'High', 'Medium', 'Low');

-- V05  Technician performance: tickets, completed, SLA breaches, average CSAT
WITH base AS (
  SELECT t.*, s.resolution_hours AS target_hours,
         TIMESTAMPDIFF(SECOND, t.created_at, t.resolved_at) / 3600 AS hrs
  FROM tickets t JOIN sla s ON s.sla_id = t.sla_id
)
SELECT te.technician_name, COUNT(*) AS total_tickets,
       SUM(b.status IN ('Resolved','Closed')) AS completed,
       SUM(b.hrs > b.target_hours) AS sla_breaches,
       ROUND(AVG(b.satisfaction_rating), 2) AS avg_csat
FROM base b JOIN technicians te ON te.technician_id = b.technician_id
GROUP BY te.technician_name
ORDER BY sla_breaches DESC, te.technician_name;

-- V06  Department performance: tickets, completion %, SLA compliance
WITH base AS (
  SELECT t.*, s.resolution_hours AS target_hours,
         TIMESTAMPDIFF(SECOND, t.created_at, t.resolved_at) / 3600 AS hrs
  FROM tickets t JOIN sla s ON s.sla_id = t.sla_id
)
SELECT d.department_name, COUNT(*) AS total_tickets,
       ROUND(100 * SUM(b.status IN ('Resolved','Closed')) / COUNT(*), 2) AS completion_pct,
       SUM(b.hrs > b.target_hours) AS sla_breaches,
       ROUND(100 - 100 * SUM(b.hrs > b.target_hours) / SUM(b.status IN ('Resolved','Closed')), 2) AS sla_compliance_pct
FROM base b
JOIN employees e   ON e.employee_id = b.employee_id
JOIN departments d ON d.department_id = e.department_id
GROUP BY d.department_name
ORDER BY completion_pct DESC;

-- V07  Ticket trend: tickets created and SLA compliance per month
WITH base AS (
  SELECT t.*, s.resolution_hours AS target_hours,
         TIMESTAMPDIFF(SECOND, t.created_at, t.resolved_at) / 3600 AS hrs
  FROM tickets t JOIN sla s ON s.sla_id = t.sla_id
)
SELECT DATE_FORMAT(created_at, '%Y-%m') AS month, COUNT(*) AS tickets_created,
       SUM(status IN ('Resolved','Closed')) AS completed,
       SUM(hrs > target_hours) AS sla_breaches,
       ROUND(100 - 100 * SUM(hrs > target_hours) / SUM(status IN ('Resolved','Closed')), 2) AS sla_compliance_pct
FROM base
GROUP BY DATE_FORMAT(created_at, '%Y-%m')
ORDER BY month;

-- V08  Average resolution hours by category (completed tickets only)
SELECT c.category_name, ROUND(AVG(TIMESTAMPDIFF(SECOND, t.created_at, t.resolved_at) / 3600), 2) AS avg_resolution_hrs
FROM tickets t JOIN categories c ON c.category_id = t.category_id
WHERE t.status IN ('Resolved','Closed')
GROUP BY c.category_name
ORDER BY avg_resolution_hrs DESC;
