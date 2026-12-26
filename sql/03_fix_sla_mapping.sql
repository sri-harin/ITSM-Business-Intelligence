-- =====================================================================
-- 03_fix_sla_mapping.sql  -  ONLY for an EXISTING itsm_db that still has the old, wrong sla_id values
--
-- Problem found in the audit: every one of the 500 tickets had an sla_id that belonged to a
-- DIFFERENT priority (e.g. a High ticket carried the Critical 4-hour SLA).
-- Rule applied: a ticket's sla_id = the sla row whose priority equals the ticket's priority.
-- If you built the database fresh from 01 + 02 (using the corrected CSV) you do NOT need this file.
-- =====================================================================
USE itsm_db;

-- Step 1 (read-only): how many tickets are wrong right now?
SELECT COUNT(*) AS tickets_with_wrong_sla
FROM tickets t JOIN sla s ON s.sla_id = t.sla_id
WHERE s.priority <> t.priority;

-- Step 2: correct them
UPDATE tickets t
JOIN sla s ON s.priority = t.priority
SET t.sla_id = s.sla_id
WHERE t.sla_id <> s.sla_id;

-- Step 3 (read-only): must now return 0
SELECT COUNT(*) AS tickets_with_wrong_sla_after_fix
FROM tickets t JOIN sla s ON s.sla_id = t.sla_id
WHERE s.priority <> t.priority;

-- Step 4 (optional, only if your old tables lack it): make the database enforce the rule from now on.
-- ALTER TABLE sla     ADD UNIQUE KEY uq_sla_id_priority (sla_id, priority);
-- ALTER TABLE tickets ADD CONSTRAINT fk_ticket_sla_priority
--        FOREIGN KEY (sla_id, priority) REFERENCES sla (sla_id, priority);
-- (The priority column types in both tables must match, e.g. both ENUM or both VARCHAR(20).)
