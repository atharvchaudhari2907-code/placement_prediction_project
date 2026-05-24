-- ============================================================
-- FILE: 01_database_setup.sql
-- PROJECT: Placement Data Analysis & Prediction System
-- AUTHOR: [Your Name]
-- DATE: 2025
-- ============================================================

-- ─────────────────────────────────────────
-- STEP 1: Create Database
-- ─────────────────────────────────────────
DROP DATABASE IF EXISTS placement_db;
CREATE DATABASE placement_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE placement_db;

-- ─────────────────────────────────────────
-- STEP 2: Create Main Students Table
-- ─────────────────────────────────────────
CREATE TABLE students (
    student_id          INT PRIMARY KEY AUTO_INCREMENT,
    gender              ENUM('Male', 'Female') NOT NULL,
    age                 TINYINT UNSIGNED NOT NULL CHECK (age BETWEEN 17 AND 30),
    degree              VARCHAR(20) NOT NULL,
    branch              VARCHAR(50) NOT NULL,
    cgpa                DECIMAL(4,2) NOT NULL CHECK (cgpa BETWEEN 0.00 AND 10.00),
    backlogs            TINYINT UNSIGNED DEFAULT 0,
    internships         TINYINT UNSIGNED DEFAULT 0,
    certifications      TINYINT UNSIGNED DEFAULT 0,
    coding_skills       TINYINT UNSIGNED NOT NULL CHECK (coding_skills BETWEEN 1 AND 10),
    communication_skills TINYINT UNSIGNED NOT NULL CHECK (communication_skills BETWEEN 1 AND 10),
    aptitude_score      TINYINT UNSIGNED NOT NULL CHECK (aptitude_score BETWEEN 0 AND 100),
    projects            TINYINT UNSIGNED DEFAULT 0,
    placed              TINYINT(1) NOT NULL DEFAULT 0,
    company_type        VARCHAR(20) DEFAULT NULL,
    package_lpa         DECIMAL(5,2) DEFAULT 0.00,
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────
-- STEP 3: Create Indexes for performance
-- ─────────────────────────────────────────
CREATE INDEX idx_branch   ON students(branch);
CREATE INDEX idx_placed   ON students(placed);
CREATE INDEX idx_cgpa     ON students(cgpa);
CREATE INDEX idx_degree   ON students(degree);

-- ─────────────────────────────────────────
-- STEP 4: Create Placement Summary Table
-- ─────────────────────────────────────────
CREATE TABLE placement_summary (
    summary_id          INT PRIMARY KEY AUTO_INCREMENT,
    branch              VARCHAR(50),
    total_students      INT,
    placed_count        INT,
    placement_pct       DECIMAL(5,2),
    avg_package         DECIMAL(5,2),
    max_package         DECIMAL(5,2),
    updated_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────
-- STEP 5: Sample Data Insert (50 rows)
-- Run your full CSV import separately
-- ─────────────────────────────────────────
INSERT INTO students
(gender, age, degree, branch, cgpa, backlogs, internships, certifications,
 coding_skills, communication_skills, aptitude_score, projects, placed, company_type, package_lpa)
VALUES
('Male',   21, 'B.Tech', 'CSE',   8.5, 0, 2, 3, 9, 8, 85, 4, 1, 'MNC',     12.5),
('Female', 22, 'B.Tech', 'CSE',   9.1, 0, 3, 4, 9, 9, 90, 5, 1, 'MNC',     18.0),
('Male',   21, 'B.Tech', 'IT',    7.8, 0, 1, 2, 8, 7, 78, 3, 1, 'IT',       7.5),
('Female', 22, 'B.Tech', 'ECE',   7.2, 1, 1, 1, 6, 7, 65, 2, 0, NULL,       0.0),
('Male',   23, 'B.Tech', 'Mech',  6.5, 2, 0, 1, 4, 6, 55, 1, 0, NULL,       0.0),
('Female', 21, 'B.Tech', 'CSE',   8.9, 0, 2, 3, 8, 9, 88, 4, 1, 'Startup',  9.0),
('Male',   22, 'B.Tech', 'IT',    7.5, 1, 1, 2, 7, 6, 70, 3, 1, 'IT',       6.0),
('Male',   21, 'B.Tech', 'Civil', 6.0, 3, 0, 0, 3, 5, 45, 1, 0, NULL,       0.0),
('Female', 22, 'B.Tech', 'CSE',   9.5, 0, 3, 5, 10, 9, 95, 6, 1, 'MNC',    16.5),
('Male',   23, 'B.Tech', 'ECE',   7.0, 1, 1, 2, 6, 6, 68, 2, 1, 'PSU',      5.5),
('Female', 21, 'BCA',    'CSE',   8.0, 0, 2, 3, 7, 8, 80, 3, 1, 'IT',       5.5),
('Male',   22, 'B.Tech', 'Mech',  7.8, 0, 1, 1, 5, 7, 72, 2, 1, 'PSU',      6.0),
('Female', 23, 'MCA',    'IT',    8.2, 0, 2, 3, 8, 8, 82, 4, 1, 'IT',       8.0),
('Male',   21, 'B.Tech', 'CSE',   6.8, 2, 0, 1, 5, 5, 58, 1, 0, NULL,       0.0),
('Female', 22, 'B.Tech', 'ECE',   8.5, 0, 2, 2, 7, 8, 83, 3, 1, 'MNC',     10.0),
('Male',   24, 'MBA',    'Finance',7.5, 0, 2, 2, 5, 8, 75, 2, 1, 'MNC',     9.5),
('Female', 21, 'B.Tech', 'CSE',   9.2, 0, 3, 4, 9, 9, 92, 5, 1, 'MNC',    15.0),
('Male',   22, 'B.Tech', 'IT',    6.5, 2, 0, 1, 6, 5, 55, 2, 0, NULL,       0.0),
('Female', 23, 'B.Tech', 'Civil', 7.0, 1, 1, 1, 4, 6, 60, 2, 0, NULL,       0.0),
('Male',   21, 'B.Tech', 'CSE',   8.0, 0, 2, 2, 8, 7, 80, 3, 1, 'Startup',  7.5),
('Female', 22, 'BCA',    'IT',    7.5, 0, 1, 2, 7, 7, 74, 2, 1, 'IT',       4.5),
('Male',   21, 'B.Tech', 'ECE',   7.8, 0, 1, 2, 7, 7, 76, 3, 1, 'IT',       6.5),
('Female', 23, 'B.Tech', 'CSE',   9.0, 0, 3, 4, 9, 8, 90, 5, 1, 'MNC',    14.0),
('Male',   22, 'B.Tech', 'Mech',  6.2, 3, 0, 0, 3, 5, 48, 1, 0, NULL,       0.0),
('Female', 21, 'MCA',    'CSE',   8.8, 0, 2, 3, 8, 9, 87, 4, 1, 'IT',       9.5),
('Male',   22, 'B.Tech', 'IT',    7.2, 1, 1, 1, 6, 6, 68, 2, 1, 'IT',       5.5),
('Female', 22, 'B.Tech', 'CSE',   8.6, 0, 2, 3, 8, 8, 85, 4, 1, 'MNC',    11.0),
('Male',   23, 'B.Tech', 'Civil', 6.8, 2, 0, 1, 4, 5, 52, 1, 0, NULL,       0.0),
('Female', 21, 'B.Tech', 'ECE',   8.0, 0, 2, 2, 7, 8, 79, 3, 1, 'PSU',      7.0),
('Male',   22, 'MBA',    'Marketing', 7.8, 0, 2, 2, 5, 8, 77, 2, 1, 'MNC',  8.5),
('Female', 21, 'B.Tech', 'CSE',   9.3, 0, 3, 5, 9, 9, 93, 5, 1, 'MNC',    17.0),
('Male',   23, 'B.Tech', 'IT',    6.0, 3, 0, 0, 5, 4, 50, 1, 0, NULL,       0.0),
('Female', 22, 'B.Tech', 'Mech',  7.5, 0, 1, 1, 5, 7, 70, 2, 1, 'PSU',      5.8),
('Male',   21, 'BCA',    'CSE',   8.1, 0, 2, 2, 8, 7, 82, 3, 1, 'Startup',  6.5),
('Female', 22, 'B.Tech', 'CSE',   7.8, 1, 1, 2, 7, 7, 75, 3, 1, 'IT',       7.0),
('Male',   23, 'B.Tech', 'ECE',   6.5, 2, 0, 1, 5, 5, 57, 2, 0, NULL,       0.0),
('Female', 21, 'MCA',    'IT',    8.5, 0, 2, 3, 8, 8, 85, 4, 1, 'IT',       8.5),
('Male',   22, 'B.Tech', 'Civil', 7.2, 1, 1, 1, 4, 6, 62, 2, 0, NULL,       0.0),
('Female', 23, 'B.Tech', 'CSE',   9.4, 0, 3, 4, 10, 9, 94, 6, 1, 'MNC',   16.0),
('Male',   21, 'B.Tech', 'IT',    7.0, 1, 1, 1, 6, 6, 65, 2, 1, 'IT',       5.0),
('Female', 22, 'B.Tech', 'CSE',   8.3, 0, 2, 3, 8, 8, 83, 4, 1, 'Startup',  8.0),
('Male',   23, 'B.Tech', 'Mech',  6.8, 2, 0, 1, 4, 6, 55, 1, 0, NULL,       0.0),
('Female', 21, 'BCA',    'IT',    8.0, 0, 1, 2, 7, 8, 79, 3, 1, 'IT',       5.0),
('Male',   22, 'B.Tech', 'ECE',   7.5, 0, 1, 2, 7, 7, 73, 3, 1, 'PSU',      6.5),
('Female', 23, 'MBA',    'HR',    7.8, 0, 2, 2, 5, 9, 76, 2, 1, 'MNC',      9.0),
('Male',   21, 'B.Tech', 'CSE',   9.0, 0, 3, 4, 9, 8, 90, 5, 1, 'MNC',    13.5),
('Female', 22, 'B.Tech', 'IT',    7.3, 1, 1, 1, 6, 7, 70, 2, 1, 'IT',       6.0),
('Male',   23, 'B.Tech', 'Civil', 5.8, 4, 0, 0, 3, 4, 42, 1, 0, NULL,       0.0),
('Female', 21, 'B.Tech', 'CSE',   8.7, 0, 2, 3, 8, 9, 87, 4, 1, 'MNC',    12.0),
('Male',   22, 'B.Tech', 'Mech',  7.0, 1, 1, 1, 5, 6, 65, 2, 1, 'PSU',      5.5);

-- ─────────────────────────────────────────
-- STEP 6: CSV Import Command (Reference)
-- Run this in MySQL CLI after creating table
-- ─────────────────────────────────────────
/*
LOAD DATA INFILE '/path/to/placement_data.csv'
INTO TABLE students
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(gender, age, degree, branch, cgpa, backlogs, internships, certifications,
 coding_skills, communication_skills, aptitude_score, projects, placed,
 company_type, package_lpa);
*/

-- ─────────────────────────────────────────
-- STEP 7: Verify Data Load
-- ─────────────────────────────────────────
SELECT COUNT(*) AS total_students FROM students;
SELECT placed, COUNT(*) AS count FROM students GROUP BY placed;
