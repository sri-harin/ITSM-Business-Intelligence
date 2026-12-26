USE itsm_db;

-- Q11: Technician workload ranking
SELECT
    te.technician_name,
    COUNT(t.ticket_id) AS assigned_tickets,
    RANK() OVER (ORDER BY COUNT(t.ticket_id) DESC) AS workload_rank
FROM technicians te
LEFT JOIN tickets t ON te.technician_id = t.technician_id
GROUP BY te.technician_id, te.technician_name;

-- Q12: Technician ticket completion percentage
SELECT
    te.technician_name,
    COUNT(t.ticket_id) AS total_tickets,
    SUM(t.status IN ('Resolved', 'Closed')) AS completed_tickets,
    ROUND(
        100.0 * SUM(t.status IN ('Resolved', 'Closed')) /
        NULLIF(COUNT(t.ticket_id), 0), 2
    ) AS completion_percentage
FROM technicians te
LEFT JOIN tickets t ON te.technician_id = t.technician_id
GROUP BY te.technician_id, te.technician_name
ORDER BY completion_percentage DESC;

-- Q13: Technician customer satisfaction ranking
SELECT
    te.technician_name,
    ROUND(AVG(t.satisfaction_rating), 2) AS average_csat,
    DENSE_RANK() OVER (
        ORDER BY AVG(t.satisfaction_rating) DESC
    ) AS satisfaction_rank
FROM technicians te
JOIN tickets t ON te.technician_id = t.technician_id
WHERE t.satisfaction_rating IS NOT NULL
GROUP BY te.technician_id, te.technician_name;

-- Q14: Technician-wise open ticket backlog
SELECT
    te.technician_name,
    COUNT(t.ticket_id) AS open_tickets
FROM technicians te
LEFT JOIN tickets t
    ON te.technician_id = t.technician_id
    AND t.status IN ('Open', 'Pending', 'In Progress')
GROUP BY te.technician_id, te.technician_name
ORDER BY open_tickets DESC;

-- Q15: Priority distribution handled by each technician
SELECT
    te.technician_name,
    t.priority,
    COUNT(*) AS assigned_tickets
FROM tickets t
JOIN technicians te ON t.technician_id = te.technician_id
GROUP BY te.technician_name, t.priority
ORDER BY te.technician_name, assigned_tickets DESC;