# 🎓 Placement Data Analysis & Prediction System

> **An End-to-End Industry-Level Academic Data Science Project**

---

## 📋 Project Abstract

This project presents a **comprehensive data-driven approach** to analyzing and predicting student placement outcomes using a multi-technology stack including **SQL, Python, Machine Learning, Power BI, and Streamlit**. The system processes student academic and skill data to uncover patterns affecting employability, predicts placement likelihood with ~87% accuracy, and delivers actionable career recommendations through an interactive web application.

---

## 🎯 Problem Statement

Educational institutions face challenges in identifying students at risk of non-placement. With increasing competition and diverse skill requirements from industry, a **data-driven placement prediction system** is essential to:
- Identify key factors influencing placement
- Detect at-risk students early
- Guide counseling resources effectively
- Benchmark department performance

---

## 🏆 Objectives

1. Analyze historical placement data to find significant patterns
2. Build a ML model to predict placement probability with >85% accuracy
3. Create interactive Power BI dashboards for institutional decision-making
4. Develop a Streamlit web app for real-time student prediction
5. Provide personalized improvement recommendations for students

---

## 🔧 Technologies Used

| Layer | Technology |
|-------|-----------|
| Database | MySQL 8.0 |
| Data Analysis | Python 3.10, Pandas, NumPy |
| Visualization | Matplotlib, Seaborn |
| Machine Learning | Scikit-learn, XGBoost |
| BI Dashboard | Microsoft Power BI Desktop |
| Web Application | Streamlit |
| IDE | VS Code / Jupyter Notebook |
| Version Control | Git & GitHub |

---

## 📁 Folder Structure

```
placement_project/
│
├── data/
│   └── placement_data.csv              # Raw dataset
│
├── sql/
│   ├── 01_database_setup.sql           # DB creation & schema
│   ├── 02_analysis_queries.sql         # Advanced SQL queries
│   └── 03_views_procedures.sql         # Views, Stored Procedures, Triggers
│
├── python/
│   ├── 01_data_cleaning.py             # Data preprocessing
│   └── 02_eda_analysis.py              # Exploratory Data Analysis
│
├── ml/
│   └── 03_ml_pipeline.py               # Full ML pipeline
│
├── streamlit/
│   └── app.py                          # Streamlit web application
│
├── reports/
│   └── project_report.md               # Full academic report
│
├── ppt/
│   └── presentation_content.md         # Slide-by-slide PPT content
│
├── viva/
│   └── viva_qa.md                      # Viva questions & answers
│
├── powerbi/
│   └── dashboard_guide.md              # Power BI DAX & design guide
│
├── requirements.txt                    # Python dependencies
└── README.md                           # This file
```

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup Database
```bash
mysql -u root -p < sql/01_database_setup.sql
mysql -u root -p placement_db < sql/02_analysis_queries.sql
```

### 3. Run Python Analysis
```bash
python python/01_data_cleaning.py
python python/02_eda_analysis.py
```

### 4. Train ML Model
```bash
python ml/03_ml_pipeline.py
```

### 5. Launch Streamlit App
```bash
streamlit run streamlit/app.py
```

---

## 📊 Dataset Description

| Column | Type | Description |
|--------|------|-------------|
| student_id | INT | Unique student identifier |
| gender | VARCHAR | Male / Female |
| age | INT | Student age (18–25) |
| degree | VARCHAR | B.Tech / BCA / MCA / MBA |
| branch | VARCHAR | CSE / IT / ECE / Mech / Civil |
| cgpa | FLOAT | Academic CGPA (0–10) |
| backlogs | INT | Number of backlogs |
| internships | INT | Number of internships completed |
| certifications | INT | Number of certifications |
| coding_skills | INT | Rating 1–10 |
| communication_skills | INT | Rating 1–10 |
| aptitude_score | INT | Score out of 100 |
| projects | INT | Number of projects |
| placed | INT | 1 = Placed, 0 = Not Placed |
| company_type | VARCHAR | MNC / Startup / PSU / IT |
| package_lpa | FLOAT | Salary in LPA (0 if not placed) |

---

## 📈 Key Results

- **Overall Placement Rate:** ~72%
- **Best Performing Branch:** CSE (~85% placement)
- **Average Package:** 4.8 LPA
- **Highest Package:** 18 LPA
- **ML Model Accuracy:** 87% (Random Forest)
- **Most Important Feature:** CGPA, Coding Skills, Internships

---

## 🌐 Deployment Ideas

- **Streamlit Cloud:** [streamlit.io/cloud](https://streamlit.io/cloud)
- **Heroku:** Deploy via Procfile
- **AWS EC2:** Host as a service
- **Docker:** Containerize with Dockerfile

---

## 👤 Author

**[Your Name]**  
Final Year B.Tech | Data Science  
[Your College Name]  
[Your Email] | [LinkedIn] | [GitHub]

---

## 📄 License
MIT License — Free for academic use.
