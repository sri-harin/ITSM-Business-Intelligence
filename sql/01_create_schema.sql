-- =====================================================================
-- 01_create_schema.sql
-- Enterprise ITSM & Business Intelligence System  |  database: itsm_db
--
-- Creates the six relational tables.
-- NOTE: this schema was reconstructed from the CSV headers in /database and the
-- SQL used in app/app.py. Compare it with your own Workbench schema using
--     SHOW CREATE TABLE tickets;
-- Safe to re-run: it never drops anything (CREATE ... IF NOT EXISTS).
-- Tested on MariaDB 10.11 (MySQL-compatible). Written for MySQL 8.0+.
-- =====================================================================

CREATE DATABASE IF NOT EXISTS itsm_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE itsm_db;

CREATE TABLE IF NOT EXISTS departments (
  department_id    INT          NOT NULL AUTO_INCREMENT,
  department_name  VARCHAR(100) NOT NULL,
  PRIMARY KEY (department_id),
  UNIQUE KEY uq_department_name (department_name)
);

CREATE TABLE IF NOT EXISTS employees (
  employee_id    INT          NOT NULL AUTO_INCREMENT,
  employee_name  VARCHAR(100) NOT NULL,
  email          VARCHAR(150) NOT NULL,
  department_id  INT          NOT NULL,
  joining_date   DATE         NOT NULL,
  PRIMARY KEY (employee_id),
  UNIQUE KEY uq_employee_email (email),
  CONSTRAINT fk_employee_department FOREIGN KEY (department_id) REFERENCES departments (department_id)
);

CREATE TABLE IF NOT EXISTS technicians (
  technician_id    INT          NOT NULL AUTO_INCREMENT,
  technician_name  VARCHAR(100) NOT NULL,
  email            VARCHAR(150) NOT NULL,
  specialization   VARCHAR(100) NOT NULL,
  PRIMARY KEY (technician_id),
  UNIQUE KEY uq_technician_email (email)
);

CREATE TABLE IF NOT EXISTS categories (
  category_id    INT          NOT NULL AUTO_INCREMENT,
  category_name  VARCHAR(100) NOT NULL,
  PRIMARY KEY (category_id),
  UNIQUE KEY uq_category_name (category_name)
);

-- SLA rules: ONE row per priority. This is the single source of truth for targets.
CREATE TABLE IF NOT EXISTS sla (
  sla_id            INT NOT NULL AUTO_INCREMENT,
  priority          ENUM('Critical','High','Medium','Low') NOT NULL,
  resolution_hours  INT NOT NULL,
  PRIMARY KEY (sla_id),
  UNIQUE KEY uq_sla_priority (priority),
  UNIQUE KEY uq_sla_id_priority (sla_id, priority)   -- lets tickets reference the pair below
);

CREATE TABLE IF NOT EXISTS tickets (
  ticket_id            INT          NOT NULL AUTO_INCREMENT,
  employee_id          INT          NOT NULL,
  technician_id        INT          NOT NULL,
  category_id          INT          NOT NULL,
  sla_id               INT          NOT NULL,
  subject              VARCHAR(200) NOT NULL,
  description          TEXT         NOT NULL,
  priority             ENUM('Critical','High','Medium','Low') NOT NULL,
  status               ENUM('Open','Pending','In Progress','Resolved','Closed') NOT NULL DEFAULT 'Open',
  created_at           DATETIME     NOT NULL,
  resolved_at          DATETIME     NULL,
  satisfaction_rating  TINYINT      NULL,
  PRIMARY KEY (ticket_id),
  CONSTRAINT fk_ticket_employee   FOREIGN KEY (employee_id)   REFERENCES employees   (employee_id),
  CONSTRAINT fk_ticket_technician FOREIGN KEY (technician_id) REFERENCES technicians (technician_id),
  CONSTRAINT fk_ticket_category   FOREIGN KEY (category_id)   REFERENCES categories  (category_id),
  -- SLA RULE ENFORCED BY THE DATABASE: (sla_id, priority) must match a row in `sla`,
  -- so a ticket can never carry the SLA of a different priority.
  CONSTRAINT fk_ticket_sla_priority FOREIGN KEY (sla_id, priority) REFERENCES sla (sla_id, priority),
  CONSTRAINT chk_csat_range   CHECK (satisfaction_rating IS NULL OR satisfaction_rating BETWEEN 1 AND 5),
  CONSTRAINT chk_resolved_after_created CHECK (resolved_at IS NULL OR resolved_at >= created_at),
  KEY idx_ticket_status (status),
  KEY idx_ticket_created (created_at)
);
