USE itsm_db;

-- Q01: Monthly ticket volume
SELECT
    DATE_FORMAT(created_at, '%Y-%m') AS month,
    COUNT(*) AS total_tickets
FROM tickets
GROUP BY month
ORDER BY month;

-- Q02: Monthly ticket volume by priority
SELECT
    DATE_FORMAT(created_at, '%Y-%m') AS month,
    priority,
    COUNT(*) AS ticket_count
FROM tickets
GROUP BY month, priority
ORDER BY month, priority;

-- Q03: Running total of tickets
WITH monthly AS (
    SELECT
        DATE_FORMAT(created_at, '%Y-%m') AS month,
        COUNT(*) AS monthly_tickets
    FROM tickets
    GROUP BY month
)
SELECT
    month,
    monthly_tickets,
    SUM(monthly_tickets) OVER (ORDER BY month) AS running_total
FROM monthly;

-- Q04: Month-over-month ticket growth
WITH monthly AS (
    SELECT
        DATE_FORMAT(created_at, '%Y-%m') AS month,
        COUNT(*) AS ticket_count
    FROM tickets
    GROUP BY month
),
growth AS (
    SELECT
        month,
        ticket_count,
        LAG(ticket_count) OVER (ORDER BY month) AS previous_month
    FROM monthly
)
SELECT
    month,
    ticket_count,
    previous_month,
    ROUND(
        100.0 * (ticket_count - previous_month) /
        NULLIF(previous_month, 0), 2
    ) AS growth_percentage
FROM growth;

-- Q05: Ticket volume by day of week
SELECT
    DAYNAME(created_at) AS weekday,
    COUNT(*) AS total_tickets
FROM tickets
GROUP BY DAYOFWEEK(created_at), DAYNAME(created_at)
ORDER BY DAYOFWEEK(created_at);