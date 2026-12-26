-- =====================================================================
-- 02_load_data.sql  -  loads the 500-ticket synthetic dataset from /database
--
-- Run from the PROJECT ROOT so the relative paths resolve, with local-infile on:
--     mysql --local-infile=1 -u root -p < sql/02_load_data.sql
-- Use on EMPTY tables only (re-running would hit duplicate-key errors).
-- To start over, run the optional RESET block at the bottom first.
--
-- tickets.csv stores missing values as the text NULL, so NULLIF() converts them to real NULLs.
-- =====================================================================
USE itsm_db;

LOAD DATA LOCAL INFILE 'database/departments.csv'
INTO TABLE departments FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES (department_id, department_name);

LOAD DATA LOCAL INFILE 'database/employees.csv'
INTO TABLE employees FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES (employee_id, employee_name, email, department_id, joining_date);

LOAD DATA LOCAL INFILE 'database/technicians.csv'
INTO TABLE technicians FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES (technician_id, technician_name, email, specialization);

LOAD DATA LOCAL INFILE 'database/categories.csv'
INTO TABLE categories FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES (category_id, category_name);

LOAD DATA LOCAL INFILE 'database/sla.csv'
INTO TABLE sla FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES (sla_id, priority, resolution_hours);

LOAD DATA LOCAL INFILE 'database/tickets.csv'
INTO TABLE tickets FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(ticket_id, employee_id, technician_id, category_id, sla_id, subject, description, priority, status,
 created_at, @resolved_at, @csat)
SET resolved_at = NULLIF(@resolved_at, 'NULL'),
    satisfaction_rating = NULLIF(@csat, 'NULL');

-- LOAD DATA LOCAL skips (instead of failing on) rows that break a rule, e.g. a ticket whose sla_id does not
-- belong to its priority. If the tickets count below is not 500, read the warnings printed here.
SHOW WARNINGS LIMIT 5;

-- Quick row-count check (expected: 8, 100, 8, 8, 4, 500)
SELECT (SELECT COUNT(*) FROM departments) AS departments, (SELECT COUNT(*) FROM employees) AS employees,
       (SELECT COUNT(*) FROM technicians) AS technicians, (SELECT COUNT(*) FROM categories) AS categories,
       (SELECT COUNT(*) FROM sla) AS sla, (SELECT COUNT(*) FROM tickets) AS tickets;

-- ---- OPTIONAL RESET (destructive: empties all six tables). Remove the comment marks to use. ----
-- SET FOREIGN_KEY_CHECKS = 0;
-- TRUNCATE tickets; TRUNCATE sla; TRUNCATE categories; TRUNCATE technicians; TRUNCATE employees; TRUNCATE departments;
-- SET FOREIGN_KEY_CHECKS = 1;
