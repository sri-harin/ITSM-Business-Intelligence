USE itsm_db;

-- Q21: Current ticket backlog by priority
SELECT
    priority,
    COUNT(*) AS backlog_count
FROM tickets
WHERE status IN ('Open', 'Pending', 'In Progress')
GROUP BY priority
ORDER BY FIELD(priority, 'Critical', 'High', 'Medium', 'Low');

-- Q22: Critical and High priority unresolved tickets
SELECT
    t.ticket_id,
    t.subject,
    t.priority,
    t.status,
    e.employee_name,
    d.department_name,
    te.technician_name,
    t.created_at
FROM tickets t
JOIN employees e ON t.employee_id = e.employee_id
JOIN departments d ON e.department_id = d.department_id
JOIN technicians te ON t.technician_id = te.technician_id
WHERE t.priority IN ('Critical', 'High')
  AND t.status IN ('Open', 'Pending', 'In Progress')
ORDER BY FIELD(t.priority, 'Critical', 'High'), t.created_at;

-- Q23: Customer satisfaction distribution
SELECT
    satisfaction_rating,
    COUNT(*) AS rating_count,
    ROUND(
        100.0 * COUNT(*) /
        NULLIF(
            (SELECT COUNT(*) FROM tickets
             WHERE satisfaction_rating IS NOT NULL), 0
        ), 2
    ) AS percentage
FROM tickets
WHERE satisfaction_rating IS NOT NULL
GROUP BY satisfaction_rating
ORDER BY satisfaction_rating DESC;

-- Q24: Department-wise unresolved workload
SELECT
    d.department_name,
    COUNT(*) AS unresolved_tickets,
    SUM(t.priority = 'Critical') AS critical_backlog,
    SUM(t.priority = 'High') AS high_backlog,
    SUM(t.priority = 'Medium') AS medium_backlog,
    SUM(t.priority = 'Low') AS low_backlog
FROM tickets t
JOIN employees e ON t.employee_id = e.employee_id
JOIN departments d ON e.department_id = d.department_id
WHERE t.status IN ('Open', 'Pending', 'In Progress')
GROUP BY d.department_name
ORDER BY critical_backlog DESC, unresolved_tickets DESC;