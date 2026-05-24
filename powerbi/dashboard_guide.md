# 📊 Power BI Dashboard Guide
## Placement Data Analysis & Prediction System

---

## 🎨 Theme & Color Palette

```
Primary Blue    : #1a3c6e
Accent Red      : #e74c3c
Success Green   : #2ecc71
Warning Orange  : #f39c12
Background      : #f8f9fa
Card Background : #ffffff
Text Dark       : #2c3e50
```

**Font:** Segoe UI (all elements)  
**Report Theme:** Dark header, light body

---

## 📐 Report Pages Overview

| Page | Title | Purpose |
|------|-------|---------|
| 1 | Executive Overview | KPIs, placement share |
| 2 | Skills & Factors | Skills vs placement analysis |
| 3 | Salary Analysis | Package trends & distribution |
| 4 | Prediction Insights | ML results, feature importance |

---

## 📋 PAGE 1 — EXECUTIVE OVERVIEW

### Layout (1280 × 720 px)

```
┌──────────────────────────────────────────────────────┐
│  HEADER: "Placement Data Analysis Dashboard"  [Logo]  │
├─────────────┬──────────────┬─────────────┬───────────┤
│ Total       │  Placement   │  Avg Pkg    │ Highest   │
│ Students    │  Rate        │  LPA        │ Package   │
│  [500]      │  [72.4%]     │  [4.8]      │  [18.0]  │
├─────────────┴──────┬───────┴──────┬──────┴───────────┤
│                    │              │                   │
│  Placement Pie     │ Branch-wise  │ Gender Split      │
│  Chart             │ Bar Chart    │ Donut             │
│                    │              │                   │
├────────────────────┴──────────────┴───────────────────┤
│  [Branch Slicer] [Gender Slicer] [Degree Slicer]      │
└──────────────────────────────────────────────────────┘
```

### DAX Measures — Page 1

```dax
// Total Students
Total Students = COUNTROWS(students)

// Placed Students
Placed Students = CALCULATE(COUNTROWS(students), students[placed] = 1)

// Placement Rate
Placement Rate % = 
DIVIDE(
    CALCULATE(COUNTROWS(students), students[placed] = 1),
    COUNTROWS(students),
    0
) * 100

// Average Package (Placed Only)
Avg Package LPA = 
CALCULATE(
    AVERAGE(students[package_lpa]),
    students[placed] = 1
)

// Highest Package
Highest Package = MAX(students[package_lpa])

// Not Placed
Not Placed = CALCULATE(COUNTROWS(students), students[placed] = 0)

// Placement Rate Formatted
Placement Rate Label = FORMAT([Placement Rate %], "0.0") & "%"
```

### Visuals — Page 1

1. **KPI Cards (4x)** — Total Students, Placement Rate, Avg Package, Highest Package
   - Visual Type: Card
   - Format: Bold number, subtitle label, colored background

2. **Placement Donut Chart**
   - Visual: Donut/Pie Chart
   - Values: Count of students
   - Legend: placed (Yes/No with color mapping)
   - Colors: Green = Placed, Red = Not Placed

3. **Branch-Wise Placement Bar**
   - Visual: Clustered Bar Chart
   - X-axis: branch
   - Y-axis: Placement Rate %
   - Sort: Descending
   - Data Labels: On

4. **Gender Distribution Donut**
   - Visual: Donut Chart
   - Values: Count
   - Legend: gender

5. **Slicers** (horizontal pill style):
   - Branch multi-select
   - Gender single-select
   - Degree multi-select

---

## 📋 PAGE 2 — SKILLS & FACTORS ANALYSIS

### DAX Measures — Page 2

```dax
// Avg Coding Skills (Placed)
Avg Coding Placed = 
CALCULATE(
    AVERAGE(students[coding_skills]),
    students[placed] = 1
)

// Avg Coding Skills (Not Placed)  
Avg Coding Not Placed = 
CALCULATE(
    AVERAGE(students[coding_skills]),
    students[placed] = 0
)

// Placement Rate by Internship Count
Placement by Internship = 
DIVIDE(
    CALCULATE(COUNTROWS(students), students[placed] = 1),
    COUNTROWS(students),
    0
) * 100

// Certification Impact
Cert Placement Rate = 
DIVIDE(
    CALCULATE(COUNTROWS(students), students[placed] = 1),
    COUNTROWS(students),
    0
) * 100

// Backlog Placement Rate
Backlog Rate = 
DIVIDE(
    CALCULATE(COUNTROWS(students), students[placed] = 1),
    COUNTROWS(students),
    0
) * 100

// Skill Score Average
Avg Skill Score = 
AVERAGE(students[skill_score])

// High Skill Placement %
High Skill Placement = 
CALCULATE(
    [Placement Rate %],
    students[coding_skills] >= 8,
    students[communication_skills] >= 8
)
```

### Visuals — Page 2

1. **Coding Skills vs Placement — Line Chart**
   - X: coding_skills (1-10)
   - Y: Placement Rate %
   - Analytics line: constant average

2. **Communication Skills Comparison — Grouped Bar**
   - X: comm_skills band (Low/Mid/High)
   - Y: Count, split by placed

3. **Internship Impact — Waterfall / Combo**
   - X: internships (0,1,2,3)
   - Y: Placement Rate %

4. **Certification vs Package — Scatter**
   - X: certifications
   - Y: avg package_lpa

5. **Backlog Impact — Heat Table**
   - Rows: backlog count
   - Values: placement %, color-coded Red→Green

---

## 📋 PAGE 3 — SALARY ANALYSIS

### DAX Measures — Page 3

```dax
// Average Salary by Branch
Avg Salary Branch = 
CALCULATE(
    AVERAGE(students[package_lpa]),
    students[placed] = 1
)

// Salary Percentile 75
Package P75 = 
PERCENTILEINC(students[package_lpa], 0.75)

// Package > 10 LPA Count
Premium Hires = 
CALCULATE(
    COUNTROWS(students),
    students[package_lpa] > 10,
    students[placed] = 1
)

// Salary Range Label
Salary Band = 
SWITCH(
    TRUE(),
    students[package_lpa] >= 15, "15+ LPA (Premium)",
    students[package_lpa] >= 10, "10-15 LPA (High)",
    students[package_lpa] >= 6,  "6-10 LPA (Medium)",
    students[package_lpa] >= 3,  "3-6 LPA (Standard)",
    students[package_lpa] > 0,   "< 3 LPA (Entry)",
    "Not Placed"
)

// MNC Average Package
MNC Avg Package = 
CALCULATE(
    AVERAGE(students[package_lpa]),
    students[company_type] = "MNC"
)

// Running Average Package (by CGPA sorted)
Running Avg Package = 
CALCULATE(
    AVERAGE(students[package_lpa]),
    FILTER(
        ALL(students),
        students[cgpa] <= MAX(students[cgpa]) AND students[placed] = 1
    )
)
```

### Visuals — Page 3

1. **CGPA vs Package — Scatter Plot**
   - X: cgpa
   - Y: package_lpa
   - Size: coding_skills
   - Color: company_type
   - Trend line: ON

2. **Branch-Wise Avg Package — Horizontal Bar**
   - Sorted descending
   - Data labels on

3. **Company Type vs Package — Box Plot / Error Bar**
   - Y: package distribution per company type

4. **Salary Band Distribution — Stacked Bar or Donut**
   - Values: count by salary band

5. **Package Over CGPA — Line + Scatter Combo**
   - Running average overlay

---

## 📋 PAGE 4 — AI PREDICTION INSIGHTS

### DAX Measures — Page 4

```dax
// Placement Readiness Score Avg
Avg Readiness Score = AVERAGE(students[readiness_score])

// High Risk Students
High Risk Count = 
CALCULATE(
    COUNTROWS(students),
    students[readiness_score] < 40,
    students[placed] = 0
)

// At Risk but High CGPA (anomaly)
Risk Anomaly = 
CALCULATE(
    COUNTROWS(students),
    students[placed] = 0,
    students[cgpa] >= 7.5
)

// Readiness Band
Readiness Category = 
SWITCH(
    TRUE(),
    students[readiness_score] >= 80, "High Ready",
    students[readiness_score] >= 60, "Moderate",
    students[readiness_score] >= 40, "Needs Work",
    "High Risk"
)

// Feature Weight Labels (static table)
// Create a static table in PBI:
// Feature | Importance
// CGPA              | 0.22
// Coding Skills     | 0.18
// Readiness Score   | 0.16
// Aptitude Score    | 0.12
// Internships       | 0.11
// Communication     | 0.09
// Certifications    | 0.07
// Backlogs          | 0.05
```

### Visuals — Page 4

1. **Feature Importance — Horizontal Bar**
   - Data: manual table of feature importances
   - Color scale: High to Low importance

2. **Readiness Category Distribution — Donut**
   - Slices: High Ready / Moderate / Needs Work / High Risk

3. **Placement Probability Score Card** (with sparkline)

4. **Risk Matrix — Scatter**
   - X: readiness_score
   - Y: cgpa
   - Color: placed (Yes/No)
   - Quadrant lines at 60, 7.0

5. **Department Performance Ranking — Table**
   - Branch | Total | Placed | Rate% | Avg Pkg | Rank
   - Conditional formatting on Rate%

---

## 🔀 Drill-Through Setup

**From:** Any branch visual  
**To:** Branch Detail Page (create page 5)  
**Fields:** branch, student_id, cgpa, placed, package_lpa

```
Right-click any bar → Drill Through → Branch Details
Shows: Individual student table filtered by branch
```

---

## 🔘 Buttons & Navigation

Add page navigation buttons in the header:
- Overview | Skills | Salary | AI Insights
- Style: Rounded rectangle, hover highlight

---

## 💡 Power BI Pro Tips

1. Use **Bookmarks** to save "Placed Only" vs "All Students" views
2. Add **Tooltips** pages for rich hover details
3. Use **Q&A visual** for natural language queries
4. Enable **Row-Level Security** if deploying for faculty
5. Publish to **Power BI Service** for sharing
6. Schedule **data refresh** if connecting to live MySQL

---

## 📤 Publishing Steps

1. File → Publish → Power BI Service
2. Create Dashboard from Report
3. Pin key visuals to Dashboard
4. Set up email subscriptions for faculty
5. Share workspace link with placement cell
