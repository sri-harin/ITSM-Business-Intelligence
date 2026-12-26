USE itsm_db;

-- Q06: Ticket distribution by department and category
SELECT
    d.department_name,
    c.category_name,
    COUNT(*) AS total_tickets
FROM tickets t
JOIN employees e ON t.employee_id = e.employee_id
JOIN departments d ON e.department_id = d.department_id
JOIN categories c ON t.category_id = c.category_id
GROUP BY d.department_name, c.category_name
ORDER BY total_tickets DESC;

-- Q07: Priority distribution by department
SELECT
    d.department_name,
    t.priority,
    COUNT(*) AS ticket_count
FROM tickets t
JOIN employees e ON t.employee_id = e.employee_id
JOIN departments d ON e.department_id = d.department_id
GROUP BY d.department_name, t.priority
ORDER BY d.department_name, ticket_count DESC;

-- Q08: Percentage contribution of each category
SELECT
    c.category_name,
    COUNT(*) AS total_tickets,
    ROUND(
        100.0 * COUNT(*) / (SELECT COUNT(*) FROM tickets), 2
    ) AS percentage_share
FROM tickets t
JOIN categories c ON t.category_id = c.category_id
GROUP BY c.category_name
ORDER BY total_tickets DESC;

-- Q09: Top 10 employees raising the most tickets
SELECT
    e.employee_name,
    d.department_name,
    COUNT(*) AS tickets_raised
FROM tickets t
JOIN employees e ON t.employee_id = e.employee_id
JOIN departments d ON e.department_id = d.department_id
GROUP BY e.employee_id, e.employee_name, d.department_name
ORDER BY tickets_raised DESC
LIMIT 10;

-- Q10: Status distribution across categories
SELECT
    c.category_name,
    t.status,
    COUNT(*) AS ticket_count
FROM tickets t
JOIN categories c ON t.category_id = c.category_id
GROUP BY c.category_name, t.status
ORDER BY c.category_name, ticket_count DESC;