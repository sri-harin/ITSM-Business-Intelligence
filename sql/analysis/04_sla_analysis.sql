USE itsm_db;

-- Q16: Total SLA breach hours by priority
SELECT
    t.priority,
    COUNT(*) AS breached_tickets,
    ROUND(
        SUM(
            GREATEST(
                TIMESTAMPDIFF(SECOND, t.created_at, t.resolved_at) / 3600
                - s.resolution_hours,
                0
            )
        ), 2
    ) AS total_excess_hours
FROM tickets t
JOIN sla s ON t.sla_id = s.sla_id
WHERE t.status IN ('Resolved', 'Closed')
  AND TIMESTAMPDIFF(SECOND, t.created_at, t.resolved_at) / 3600
      > s.resolution_hours
GROUP BY t.priority
ORDER BY total_excess_hours DESC;

-- Q17: Monthly SLA breach trends
SELECT
    DATE_FORMAT(t.created_at, '%Y-%m') AS month,
    COUNT(*) AS completed_tickets,
    SUM(
        TIMESTAMPDIFF(SECOND, t.created_at, t.resolved_at) / 3600
        > s.resolution_hours
    ) AS breached_tickets
FROM tickets t
JOIN sla s ON t.sla_id = s.sla_id
WHERE t.status IN ('Resolved', 'Closed')
GROUP BY month
ORDER BY month;

-- Q18: Resolution time distribution
SELECT
    CASE
        WHEN hours_taken <= 4 THEN '0-4 Hours'
        WHEN hours_taken <= 8 THEN '4-8 Hours'
        WHEN hours_taken <= 24 THEN '8-24 Hours'
        WHEN hours_taken <= 48 THEN '24-48 Hours'
        ELSE 'Above 48 Hours'
    END AS resolution_bucket,
    COUNT(*) AS ticket_count
FROM (
    SELECT
        TIMESTAMPDIFF(SECOND, created_at, resolved_at) / 3600
        AS hours_taken
    FROM tickets
    WHERE status IN ('Resolved', 'Closed')
      AND resolved_at IS NOT NULL
) AS resolution_data
GROUP BY resolution_bucket
ORDER BY MIN(hours_taken);

-- Q19: Open tickets approaching or exceeding SLA targets
SELECT
    t.ticket_id,
    t.subject,
    t.priority,
    t.status,
    s.resolution_hours AS sla_target_hours,
    ROUND(
        TIMESTAMPDIFF(SECOND, t.created_at, NOW()) / 3600, 2
    ) AS elapsed_hours,
    CASE
        WHEN TIMESTAMPDIFF(SECOND, t.created_at, NOW()) / 3600
             > s.resolution_hours THEN 'SLA Exceeded'
        WHEN TIMESTAMPDIFF(SECOND, t.created_at, NOW()) / 3600
             >= s.resolution_hours * 0.8 THEN 'Approaching SLA'
        ELSE 'Within SLA'
    END AS sla_risk
FROM tickets t
JOIN sla s ON t.sla_id = s.sla_id
WHERE t.status IN ('Open', 'Pending', 'In Progress')
ORDER BY elapsed_hours DESC;

-- Q20: SLA breach distribution by category
SELECT
    c.category_name,
    COUNT(*) AS completed_tickets,
    SUM(
        TIMESTAMPDIFF(SECOND, t.created_at, t.resolved_at) / 3600
        > s.resolution_hours
    ) AS breached_tickets
FROM tickets t
JOIN categories c ON t.category_id = c.category_id
JOIN sla s ON t.sla_id = s.sla_id
WHERE t.status IN ('Resolved', 'Closed')
GROUP BY c.category_name
ORDER BY breached_tickets DESC;