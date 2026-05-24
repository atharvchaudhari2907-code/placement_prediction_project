-- ============================================================
-- FILE: 03_views_procedures.sql
-- PROJECT: Placement Data Analysis & Prediction System
-- DESCRIPTION: Views, Stored Procedures, Triggers
-- ============================================================

USE placement_db;

-- ─────────────────────────────────────────────────────────────
-- VIEW 1: Placement Summary View
-- Purpose: Quick dashboard snapshot
-- ─────────────────────────────────────────────────────────────
CREATE OR REPLACE VIEW vw_placement_summary AS
SELECT
    branch,
    COUNT(*)                                            AS total_students,
    SUM(placed)                                         AS placed_count,
    COUNT(*) - SUM(placed)                              AS not_placed_count,
    ROUND(SUM(placed) * 100.0 / COUNT(*), 2)            AS placement_pct,
    ROUND(AVG(cgpa), 2)                                 AS avg_cgpa,
    ROUND(AVG(CASE WHEN placed=1 THEN package_lpa END), 2) AS avg_package,
    MAX(package_lpa)                                    AS max_package
FROM students
GROUP BY branch;

-- Test the view
SELECT * FROM vw_placement_summary ORDER BY placement_pct DESC;


-- ─────────────────────────────────────────────────────────────
-- VIEW 2: High-Risk Students (Not Placed, CGPA > 7)
-- Purpose: Counseling target list
-- ─────────────────────────────────────────────────────────────
CREATE OR REPLACE VIEW vw_high_risk_students AS
SELECT
    student_id, gender, branch, degree, cgpa,
    backlogs, internships, coding_skills, communication_skills,
    aptitude_score, certifications
FROM students
WHERE placed = 0 AND cgpa >= 7.0
ORDER BY cgpa DESC;

SELECT * FROM vw_high_risk_students;


-- ─────────────────────────────────────────────────────────────
-- VIEW 3: Top Performers Per Branch
-- Purpose: Excellence recognition
-- ─────────────────────────────────────────────────────────────
CREATE OR REPLACE VIEW vw_branch_toppers AS
SELECT s.*
FROM students s
INNER JOIN (
    SELECT branch, MAX(package_lpa) AS max_pkg
    FROM students
    WHERE placed = 1
    GROUP BY branch
) t ON s.branch = t.branch AND s.package_lpa = t.max_pkg
WHERE s.placed = 1;

SELECT * FROM vw_branch_toppers;


-- ─────────────────────────────────────────────────────────────
-- STORED PROCEDURE 1: Get Branch Report
-- Purpose: Parameterized branch-level report
-- ─────────────────────────────────────────────────────────────
DELIMITER $$

CREATE PROCEDURE sp_branch_report(IN p_branch VARCHAR(50))
BEGIN
    SELECT
        branch,
        COUNT(*)                                            AS total_students,
        SUM(placed)                                         AS placed,
        ROUND(SUM(placed) * 100.0 / COUNT(*), 2)            AS placement_pct,
        ROUND(AVG(cgpa), 2)                                 AS avg_cgpa,
        ROUND(AVG(coding_skills), 2)                        AS avg_coding,
        ROUND(AVG(CASE WHEN placed=1 THEN package_lpa END),2) AS avg_package,
        MAX(package_lpa)                                    AS highest_package
    FROM students
    WHERE branch = p_branch;
END$$

DELIMITER ;

-- Test the procedure
CALL sp_branch_report('CSE');
CALL sp_branch_report('IT');


-- ─────────────────────────────────────────────────────────────
-- STORED PROCEDURE 2: Get Placement Readiness Score
-- Purpose: Score each student 0-100 based on profile
-- ─────────────────────────────────────────────────────────────
DELIMITER $$

CREATE PROCEDURE sp_readiness_score(IN p_student_id INT)
BEGIN
    DECLARE v_cgpa              DECIMAL(4,2);
    DECLARE v_backlogs          TINYINT;
    DECLARE v_internships       TINYINT;
    DECLARE v_coding            TINYINT;
    DECLARE v_comm              TINYINT;
    DECLARE v_aptitude          TINYINT;
    DECLARE v_certifications    TINYINT;
    DECLARE v_score             INT;

    SELECT cgpa, backlogs, internships, coding_skills,
           communication_skills, aptitude_score, certifications
    INTO v_cgpa, v_backlogs, v_internships, v_coding,
         v_comm, v_aptitude, v_certifications
    FROM students WHERE student_id = p_student_id;

    -- Score Calculation (max 100)
    SET v_score = 0;
    SET v_score = v_score + ROUND(v_cgpa * 4);                     -- CGPA: max 40
    SET v_score = v_score + LEAST(v_internships * 8, 16);          -- Internships: max 16
    SET v_score = v_score + ROUND(v_coding * 1.5);                 -- Coding: max 15
    SET v_score = v_score + ROUND(v_comm * 1);                     -- Comm: max 10
    SET v_score = v_score + ROUND(v_aptitude * 0.1);               -- Aptitude: max 10
    SET v_score = v_score + LEAST(v_certifications * 2, 6);        -- Certs: max 6
    SET v_score = v_score - (v_backlogs * 5);                      -- Penalty: backlogs
    SET v_score = GREATEST(0, LEAST(v_score, 100));                -- Clamp 0-100

    SELECT
        p_student_id AS student_id,
        v_score AS readiness_score,
        CASE
            WHEN v_score >= 80 THEN 'Highly Placement Ready'
            WHEN v_score >= 60 THEN 'Moderately Ready'
            WHEN v_score >= 40 THEN 'Needs Improvement'
            ELSE 'High Risk — Immediate Counseling Needed'
        END AS readiness_category;
END$$

DELIMITER ;

-- Test
CALL sp_readiness_score(1);
CALL sp_readiness_score(5);


-- ─────────────────────────────────────────────────────────────
-- STORED PROCEDURE 3: Insert New Student
-- Purpose: Validated data entry
-- ─────────────────────────────────────────────────────────────
DELIMITER $$

CREATE PROCEDURE sp_insert_student(
    IN p_gender VARCHAR(10),
    IN p_age TINYINT,
    IN p_degree VARCHAR(20),
    IN p_branch VARCHAR(50),
    IN p_cgpa DECIMAL(4,2),
    IN p_backlogs TINYINT,
    IN p_internships TINYINT,
    IN p_certifications TINYINT,
    IN p_coding TINYINT,
    IN p_comm TINYINT,
    IN p_aptitude TINYINT,
    IN p_projects TINYINT
)
BEGIN
    -- Input validation
    IF p_cgpa < 0 OR p_cgpa > 10 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'CGPA must be between 0 and 10';
    END IF;
    IF p_aptitude < 0 OR p_aptitude > 100 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Aptitude score must be 0-100';
    END IF;

    INSERT INTO students
        (gender, age, degree, branch, cgpa, backlogs, internships,
         certifications, coding_skills, communication_skills,
         aptitude_score, projects, placed, package_lpa)
    VALUES
        (p_gender, p_age, p_degree, p_branch, p_cgpa, p_backlogs,
         p_internships, p_certifications, p_coding, p_comm,
         p_aptitude, p_projects, 0, 0.00);

    SELECT LAST_INSERT_ID() AS new_student_id,
           'Student added successfully' AS message;
END$$

DELIMITER ;


-- ─────────────────────────────────────────────────────────────
-- TRIGGER 1: Validate Package on Insert
-- Purpose: Ensure placed=0 students don't have salary
-- ─────────────────────────────────────────────────────────────
DELIMITER $$

CREATE TRIGGER trg_validate_package_insert
BEFORE INSERT ON students
FOR EACH ROW
BEGIN
    IF NEW.placed = 0 AND NEW.package_lpa > 0 THEN
        SET NEW.package_lpa = 0.00;
    END IF;
    IF NEW.placed = 1 AND NEW.company_type IS NULL THEN
        SET NEW.company_type = 'Unknown';
    END IF;
END$$

DELIMITER ;


-- ─────────────────────────────────────────────────────────────
-- TRIGGER 2: Auto-Update Summary After Insert
-- Purpose: Keep placement_summary table in sync
-- ─────────────────────────────────────────────────────────────
DELIMITER $$

CREATE TRIGGER trg_update_summary_after_insert
AFTER INSERT ON students
FOR EACH ROW
BEGIN
    INSERT INTO placement_summary (branch, total_students, placed_count, placement_pct, avg_package, max_package)
    SELECT
        branch,
        COUNT(*),
        SUM(placed),
        ROUND(SUM(placed)*100.0/COUNT(*), 2),
        ROUND(AVG(CASE WHEN placed=1 THEN package_lpa END), 2),
        MAX(package_lpa)
    FROM students
    WHERE branch = NEW.branch
    GROUP BY branch
    ON DUPLICATE KEY UPDATE
        total_students = VALUES(total_students),
        placed_count   = VALUES(placed_count),
        placement_pct  = VALUES(placement_pct),
        avg_package    = VALUES(avg_package),
        max_package    = VALUES(max_package);
END$$

DELIMITER ;

-- ─────────────────────────────────────────────────────────────
-- Verify Views and Objects
-- ─────────────────────────────────────────────────────────────
SHOW FULL TABLES WHERE Table_type = 'VIEW';
SHOW PROCEDURE STATUS WHERE Db = 'placement_db';
SHOW TRIGGERS FROM placement_db;
