-- ============================================================
-- FILE: 02_analysis_queries.sql
-- PROJECT: Placement Data Analysis & Prediction System
-- DESCRIPTION: 20+ Advanced SQL Analysis Queries
-- ============================================================

USE placement_db;

-- ─────────────────────────────────────────────────────────────
-- QUERY 1: Overall Placement Percentage
-- Purpose: High-level placement KPI
-- ─────────────────────────────────────────────────────────────
SELECT
    COUNT(*)                                        AS total_students,
    SUM(placed)                                     AS placed_students,
    COUNT(*) - SUM(placed)                          AS not_placed,
    ROUND(SUM(placed) * 100.0 / COUNT(*), 2)        AS placement_pct
FROM students;

-- ─────────────────────────────────────────────────────────────
-- QUERY 2: Branch-Wise Placement Rate (Sorted Best to Worst)
-- Purpose: Compare departments' placement performance
-- ─────────────────────────────────────────────────────────────
SELECT
    branch,
    COUNT(*)                                            AS total,
    SUM(placed)                                         AS placed,
    COUNT(*) - SUM(placed)                              AS not_placed,
    ROUND(SUM(placed) * 100.0 / COUNT(*), 2)            AS placement_pct,
    ROUND(AVG(CASE WHEN placed = 1 THEN package_lpa END), 2) AS avg_package_lpa
FROM students
GROUP BY branch
ORDER BY placement_pct DESC;

-- ─────────────────────────────────────────────────────────────
-- QUERY 3: Average & Max Salary by Branch
-- Purpose: Salary benchmarking per department
-- ─────────────────────────────────────────────────────────────
SELECT
    branch,
    ROUND(AVG(package_lpa), 2)          AS avg_package,
    MAX(package_lpa)                    AS max_package,
    MIN(CASE WHEN package_lpa > 0 THEN package_lpa END) AS min_package,
    COUNT(CASE WHEN placed = 1 THEN 1 END) AS hired_count
FROM students
GROUP BY branch
HAVING hired_count > 0
ORDER BY avg_package DESC;

-- ─────────────────────────────────────────────────────────────
-- QUERY 4: Top 10 Students by Package
-- Purpose: Identify high performers
-- ─────────────────────────────────────────────────────────────
SELECT
    student_id, gender, branch, degree,
    cgpa, coding_skills, internships, certifications,
    company_type, package_lpa
FROM students
WHERE placed = 1
ORDER BY package_lpa DESC
LIMIT 10;

-- ─────────────────────────────────────────────────────────────
-- QUERY 5: Internship Impact on Placement
-- Purpose: Does internship experience improve placement?
-- ─────────────────────────────────────────────────────────────
SELECT
    internships,
    COUNT(*)                                        AS students,
    SUM(placed)                                     AS placed,
    ROUND(SUM(placed) * 100.0 / COUNT(*), 2)        AS placement_pct,
    ROUND(AVG(CASE WHEN placed = 1 THEN package_lpa END), 2) AS avg_package
FROM students
GROUP BY internships
ORDER BY internships;

-- ─────────────────────────────────────────────────────────────
-- QUERY 6: CGPA Band Analysis
-- Purpose: How does CGPA range correlate with placement?
-- ─────────────────────────────────────────────────────────────
SELECT
    CASE
        WHEN cgpa >= 9.0 THEN 'Exceptional (9-10)'
        WHEN cgpa >= 8.0 THEN 'Excellent (8-9)'
        WHEN cgpa >= 7.0 THEN 'Good (7-8)'
        WHEN cgpa >= 6.0 THEN 'Average (6-7)'
        ELSE                   'Below Average (<6)'
    END AS cgpa_band,
    COUNT(*)                                        AS students,
    SUM(placed)                                     AS placed,
    ROUND(SUM(placed) * 100.0 / COUNT(*), 2)        AS placement_pct,
    ROUND(AVG(CASE WHEN placed = 1 THEN package_lpa END), 2) AS avg_package
FROM students
GROUP BY cgpa_band
ORDER BY placement_pct DESC;

-- ─────────────────────────────────────────────────────────────
-- QUERY 7: Coding Skills vs Placement Rate
-- Purpose: Impact of technical skill on hiring
-- ─────────────────────────────────────────────────────────────
SELECT
    coding_skills,
    COUNT(*)                                        AS students,
    SUM(placed)                                     AS placed,
    ROUND(SUM(placed) * 100.0 / COUNT(*), 2)        AS placement_pct
FROM students
GROUP BY coding_skills
ORDER BY coding_skills DESC;

-- ─────────────────────────────────────────────────────────────
-- QUERY 8: Backlog Impact on Placement
-- Purpose: Does having backlogs hurt placement chances?
-- ─────────────────────────────────────────────────────────────
SELECT
    CASE
        WHEN backlogs = 0 THEN 'No Backlogs'
        WHEN backlogs = 1 THEN '1 Backlog'
        WHEN backlogs = 2 THEN '2 Backlogs'
        ELSE '3+ Backlogs'
    END AS backlog_group,
    COUNT(*)                                        AS students,
    SUM(placed)                                     AS placed,
    ROUND(SUM(placed) * 100.0 / COUNT(*), 2)        AS placement_pct
FROM students
GROUP BY backlog_group
ORDER BY placement_pct DESC;

-- ─────────────────────────────────────────────────────────────
-- QUERY 9: Certification Impact
-- Purpose: Does having more certifications help?
-- ─────────────────────────────────────────────────────────────
SELECT
    certifications,
    COUNT(*)                                        AS students,
    SUM(placed)                                     AS placed,
    ROUND(SUM(placed) * 100.0 / COUNT(*), 2)        AS placement_pct,
    ROUND(AVG(CASE WHEN placed = 1 THEN package_lpa END), 2) AS avg_package
FROM students
GROUP BY certifications
ORDER BY certifications;

-- ─────────────────────────────────────────────────────────────
-- QUERY 10: Gender-Based Placement Analysis
-- Purpose: Identify gender placement gap
-- ─────────────────────────────────────────────────────────────
SELECT
    gender,
    COUNT(*)                                        AS students,
    SUM(placed)                                     AS placed,
    ROUND(SUM(placed) * 100.0 / COUNT(*), 2)        AS placement_pct,
    ROUND(AVG(CASE WHEN placed = 1 THEN package_lpa END), 2) AS avg_package,
    MAX(package_lpa)                                AS max_package
FROM students
GROUP BY gender;

-- ─────────────────────────────────────────────────────────────
-- QUERY 11: Company Type Distribution
-- Purpose: Which company type hires the most?
-- ─────────────────────────────────────────────────────────────
SELECT
    company_type,
    COUNT(*)                    AS students_hired,
    ROUND(AVG(package_lpa), 2)  AS avg_package,
    MAX(package_lpa)            AS max_package,
    MIN(package_lpa)            AS min_package
FROM students
WHERE placed = 1
GROUP BY company_type
ORDER BY avg_package DESC;

-- ─────────────────────────────────────────────────────────────
-- QUERY 12: Degree-Wise Placement Analysis
-- Purpose: Which degree has best outcome?
-- ─────────────────────────────────────────────────────────────
SELECT
    degree,
    COUNT(*)                                        AS total,
    SUM(placed)                                     AS placed,
    ROUND(SUM(placed) * 100.0 / COUNT(*), 2)        AS placement_pct,
    ROUND(AVG(cgpa), 2)                             AS avg_cgpa,
    ROUND(AVG(CASE WHEN placed = 1 THEN package_lpa END), 2) AS avg_package
FROM students
GROUP BY degree
ORDER BY placement_pct DESC;

-- ─────────────────────────────────────────────────────────────
-- QUERY 13: Students Above Average CGPA but NOT Placed (At-Risk)
-- Purpose: Identify anomalous non-placements
-- ─────────────────────────────────────────────────────────────
SELECT
    student_id, gender, branch, cgpa,
    coding_skills, communication_skills, backlogs, internships
FROM students
WHERE placed = 0
  AND cgpa > (SELECT AVG(cgpa) FROM students)
ORDER BY cgpa DESC;

-- ─────────────────────────────────────────────────────────────
-- QUERY 14: Aptitude Score Analysis
-- Purpose: How does aptitude correlate with placement?
-- ─────────────────────────────────────────────────────────────
SELECT
    CASE
        WHEN aptitude_score >= 90 THEN '90-100 (Excellent)'
        WHEN aptitude_score >= 75 THEN '75-89 (Good)'
        WHEN aptitude_score >= 60 THEN '60-74 (Average)'
        ELSE 'Below 60 (Poor)'
    END AS aptitude_band,
    COUNT(*)                                        AS students,
    SUM(placed)                                     AS placed,
    ROUND(SUM(placed) * 100.0 / COUNT(*), 2)        AS placement_pct
FROM students
GROUP BY aptitude_band
ORDER BY placement_pct DESC;

-- ─────────────────────────────────────────────────────────────
-- QUERY 15: Subquery — Students with Package Above Branch Average
-- Purpose: Identify overperformers per branch
-- ─────────────────────────────────────────────────────────────
SELECT
    s.student_id, s.branch, s.cgpa, s.package_lpa,
    branch_avg.avg_pkg AS branch_avg_package
FROM students s
JOIN (
    SELECT branch, ROUND(AVG(package_lpa), 2) AS avg_pkg
    FROM students
    WHERE placed = 1
    GROUP BY branch
) AS branch_avg ON s.branch = branch_avg.branch
WHERE s.placed = 1
  AND s.package_lpa > branch_avg.avg_pkg
ORDER BY s.branch, s.package_lpa DESC;

-- ─────────────────────────────────────────────────────────────
-- QUERY 16: Skill Combination Analysis (High Code + High Comm)
-- Purpose: Does having both skills guarantee placement?
-- ─────────────────────────────────────────────────────────────
SELECT
    CASE
        WHEN coding_skills >= 8 AND communication_skills >= 8 THEN 'High Both'
        WHEN coding_skills >= 8 AND communication_skills < 8  THEN 'High Code Only'
        WHEN coding_skills < 8  AND communication_skills >= 8 THEN 'High Comm Only'
        ELSE 'Average Both'
    END AS skill_category,
    COUNT(*)                                        AS students,
    SUM(placed)                                     AS placed,
    ROUND(SUM(placed) * 100.0 / COUNT(*), 2)        AS placement_pct
FROM students
GROUP BY skill_category
ORDER BY placement_pct DESC;

-- ─────────────────────────────────────────────────────────────
-- QUERY 17: Rolling Rank of Students by CGPA within Branch
-- Purpose: Percentile ranking per department
-- ─────────────────────────────────────────────────────────────
SELECT
    student_id, branch, cgpa,
    RANK()       OVER (PARTITION BY branch ORDER BY cgpa DESC) AS rank_in_branch,
    DENSE_RANK() OVER (PARTITION BY branch ORDER BY cgpa DESC) AS dense_rank,
    PERCENT_RANK() OVER (PARTITION BY branch ORDER BY cgpa DESC) AS percentile
FROM students
ORDER BY branch, rank_in_branch;

-- ─────────────────────────────────────────────────────────────
-- QUERY 18: Project Impact on Placement
-- ─────────────────────────────────────────────────────────────
SELECT
    projects,
    COUNT(*)                                        AS students,
    SUM(placed)                                     AS placed,
    ROUND(SUM(placed) * 100.0 / COUNT(*), 2)        AS placement_pct,
    ROUND(AVG(CASE WHEN placed = 1 THEN package_lpa END), 2) AS avg_package
FROM students
GROUP BY projects
ORDER BY projects;

-- ─────────────────────────────────────────────────────────────
-- QUERY 19: Multi-factor High Performer Profile
-- Purpose: Profile of students who got > 10 LPA
-- ─────────────────────────────────────────────────────────────
SELECT
    ROUND(AVG(cgpa), 2)                 AS avg_cgpa,
    ROUND(AVG(coding_skills), 2)        AS avg_coding,
    ROUND(AVG(communication_skills), 2) AS avg_communication,
    ROUND(AVG(internships), 2)          AS avg_internships,
    ROUND(AVG(certifications), 2)       AS avg_certifications,
    ROUND(AVG(aptitude_score), 2)       AS avg_aptitude,
    ROUND(AVG(backlogs), 2)             AS avg_backlogs
FROM students
WHERE package_lpa > 10;

-- ─────────────────────────────────────────────────────────────
-- QUERY 20: Age Group Distribution with Placement Rate
-- ─────────────────────────────────────────────────────────────
SELECT
    age,
    COUNT(*)                                    AS students,
    SUM(placed)                                 AS placed,
    ROUND(SUM(placed) * 100.0 / COUNT(*), 2)    AS placement_pct
FROM students
GROUP BY age
ORDER BY age;
