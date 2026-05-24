"""
============================================================
FILE: 01_data_cleaning.py
PROJECT: Placement Data Analysis & Prediction System
DESCRIPTION: Data Loading, Cleaning, and Preprocessing
============================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────
INPUT_PATH  = "../data/placement_data.csv"
OUTPUT_PATH = "../data/placement_cleaned.csv"
REPORT_PATH = "../reports/cleaning_report.txt"

os.makedirs("../data", exist_ok=True)
os.makedirs("../reports", exist_ok=True)
os.makedirs("../charts", exist_ok=True)

# ─────────────────────────────────────────
# STEP 1: Generate Synthetic Dataset
# (Replace with your actual CSV)
# ─────────────────────────────────────────
np.random.seed(42)

def generate_dataset(n=500):
    branches      = ['CSE', 'IT', 'ECE', 'Mech', 'Civil', 'MBA-Finance', 'MBA-HR', 'MCA']
    branch_wts    = [0.25, 0.20, 0.18, 0.15, 0.10, 0.05, 0.04, 0.03]
    degrees       = ['B.Tech', 'BCA', 'MCA', 'MBA']
    genders       = ['Male', 'Female']
    company_types = ['MNC', 'IT', 'Startup', 'PSU']

    data = {
        'student_id':            range(1, n + 1),
        'gender':                np.random.choice(genders, n),
        'age':                   np.random.randint(20, 24, n),
        'degree':                np.random.choice(degrees, n, p=[0.70, 0.10, 0.12, 0.08]),
        'branch':                np.random.choice(branches, n, p=branch_wts),
        'cgpa':                  np.round(np.random.normal(7.5, 1.0, n).clip(4.5, 10.0), 2),
        'backlogs':              np.random.choice([0, 1, 2, 3, 4], n, p=[0.55, 0.22, 0.12, 0.07, 0.04]),
        'internships':           np.random.choice([0, 1, 2, 3], n, p=[0.30, 0.40, 0.22, 0.08]),
        'certifications':        np.random.choice([0, 1, 2, 3, 4, 5], n, p=[0.15, 0.25, 0.28, 0.18, 0.09, 0.05]),
        'coding_skills':         np.random.randint(3, 11, n),
        'communication_skills':  np.random.randint(3, 11, n),
        'aptitude_score':        np.random.randint(40, 101, n),
        'projects':              np.random.choice([0, 1, 2, 3, 4, 5], n, p=[0.10, 0.25, 0.30, 0.20, 0.10, 0.05]),
    }

    df = pd.DataFrame(data)

    # Placement logic (realistic: CGPA + skills → placed)
    placement_score = (
        df['cgpa'] * 0.30 +
        df['coding_skills'] * 0.25 +
        df['communication_skills'] * 0.15 +
        df['aptitude_score'] / 100 * 15 +
        df['internships'] * 3 +
        df['certifications'] * 1.5 -
        df['backlogs'] * 4
    )
    placement_prob  = 1 / (1 + np.exp(-(placement_score - 12) / 2))
    df['placed']    = (np.random.random(n) < placement_prob).astype(int)

    # Company type & package (only if placed)
    df['company_type'] = None
    df['package_lpa']  = 0.0

    placed_mask = df['placed'] == 1
    n_placed    = placed_mask.sum()
    df.loc[placed_mask, 'company_type'] = np.random.choice(
        company_types, n_placed, p=[0.35, 0.40, 0.15, 0.10])

    # Package based on cgpa + company type
    base_pkg = df.loc[placed_mask, 'cgpa'] * 1.2 + np.random.normal(0, 1, n_placed)
    df.loc[placed_mask & (df['company_type'] == 'MNC'),     'package_lpa'] = \
        (base_pkg[df.loc[placed_mask, 'company_type'] == 'MNC'] * 1.5).clip(5, 22)
    df.loc[placed_mask & (df['company_type'] == 'IT'),      'package_lpa'] = \
        (base_pkg[df.loc[placed_mask, 'company_type'] == 'IT'] * 1.1).clip(3, 15)
    df.loc[placed_mask & (df['company_type'] == 'Startup'), 'package_lpa'] = \
        (base_pkg[df.loc[placed_mask, 'company_type'] == 'Startup'] * 0.9).clip(3, 12)
    df.loc[placed_mask & (df['company_type'] == 'PSU'),     'package_lpa'] = \
        (base_pkg[df.loc[placed_mask, 'company_type'] == 'PSU'] * 0.8).clip(3, 10)

    df['package_lpa'] = df['package_lpa'].round(2)

    # Introduce some nulls intentionally (5%)
    null_cols = ['certifications', 'company_type', 'package_lpa']
    for col in null_cols:
        null_idx = np.random.choice(df.index, size=int(n * 0.02), replace=False)
        df.loc[null_idx, col] = np.nan

    # Introduce duplicates (2%)
    dup_rows = df.sample(frac=0.02, random_state=42)
    df = pd.concat([df, dup_rows], ignore_index=True)

    return df


# ─────────────────────────────────────────
# STEP 2: Load Data
# ─────────────────────────────────────────
print("=" * 60)
print("  PLACEMENT DATA — CLEANING & PREPROCESSING")
print("=" * 60)

try:
    df = pd.read_csv(INPUT_PATH)
    print(f"\n✅ Loaded dataset from {INPUT_PATH}")
except FileNotFoundError:
    print("\n⚠️  CSV not found — generating synthetic dataset…")
    df = generate_dataset(500)
    df.to_csv(INPUT_PATH, index=False)
    print(f"✅ Synthetic dataset saved to {INPUT_PATH}")

print(f"\n📐 Shape: {df.shape[0]} rows × {df.shape[1]} columns")
print(f"\n🔍 First 5 rows:\n{df.head()}")


# ─────────────────────────────────────────
# STEP 3: Initial Profiling
# ─────────────────────────────────────────
print("\n" + "─" * 50)
print("STEP 3: DATA PROFILING")
print("─" * 50)
print(f"\n📋 Column Data Types:\n{df.dtypes}")
print(f"\n📊 Basic Statistics:\n{df.describe().T}")
print(f"\n❓ Missing Values:\n{df.isnull().sum()}")
print(f"\n🔁 Duplicate Rows: {df.duplicated().sum()}")


# ─────────────────────────────────────────
# STEP 4: Handle Duplicates
# ─────────────────────────────────────────
print("\n" + "─" * 50)
print("STEP 4: REMOVING DUPLICATES")
print("─" * 50)
before = df.shape[0]
df.drop_duplicates(inplace=True)
after = df.shape[0]
print(f"  Removed {before - after} duplicate rows. Remaining: {after}")


# ─────────────────────────────────────────
# STEP 5: Handle Missing Values
# ─────────────────────────────────────────
print("\n" + "─" * 50)
print("STEP 5: HANDLING MISSING VALUES")
print("─" * 50)

# Numerical: fill with median
num_cols = ['certifications', 'package_lpa']
for col in num_cols:
    if col in df.columns and df[col].isnull().sum() > 0:
        median_val = df[col].median()
        df[col].fillna(median_val, inplace=True)
        print(f"  '{col}' — filled {df[col].isnull().sum()} nulls with median={median_val}")

# Categorical: fill with mode
cat_cols = ['company_type']
for col in cat_cols:
    if col in df.columns and df[col].isnull().sum() > 0:
        mode_val = df[col].mode()[0]
        df[col].fillna(mode_val, inplace=True)
        print(f"  '{col}' — filled nulls with mode='{mode_val}'")

print(f"\n  Remaining nulls after treatment:\n{df.isnull().sum()}")


# ─────────────────────────────────────────
# STEP 6: Outlier Detection & Capping
# ─────────────────────────────────────────
print("\n" + "─" * 50)
print("STEP 6: OUTLIER DETECTION (IQR Method)")
print("─" * 50)

outlier_cols = ['cgpa', 'aptitude_score', 'package_lpa', 'coding_skills']
for col in outlier_cols:
    Q1, Q3 = df[col].quantile(0.25), df[col].quantile(0.75)
    IQR    = Q3 - Q1
    lower  = Q1 - 1.5 * IQR
    upper  = Q3 + 1.5 * IQR
    n_out  = ((df[col] < lower) | (df[col] > upper)).sum()
    df[col] = df[col].clip(lower, upper)
    print(f"  '{col}' — {n_out} outliers capped to [{lower:.2f}, {upper:.2f}]")


# ─────────────────────────────────────────
# STEP 7: Data Type Corrections
# ─────────────────────────────────────────
print("\n" + "─" * 50)
print("STEP 7: DATA TYPE CORRECTIONS")
print("─" * 50)

df['placed']       = df['placed'].astype(int)
df['backlogs']     = df['backlogs'].astype(int)
df['internships']  = df['internships'].astype(int)
df['certifications'] = df['certifications'].astype(int)
df['package_lpa']  = df['package_lpa'].round(2)
df['cgpa']         = df['cgpa'].round(2)
print("  ✅ Data types standardised.")


# ─────────────────────────────────────────
# STEP 8: Feature Engineering
# ─────────────────────────────────────────
print("\n" + "─" * 50)
print("STEP 8: FEATURE ENGINEERING")
print("─" * 50)

# Overall skill score
df['skill_score'] = (
    df['coding_skills'] * 0.4 +
    df['communication_skills'] * 0.3 +
    (df['aptitude_score'] / 10) * 0.3
).round(2)

# Placement readiness score (0-100)
df['readiness_score'] = (
    df['cgpa'] * 4 +
    df['internships'] * 5 +
    df['certifications'] * 2 +
    df['skill_score'] * 3 -
    df['backlogs'] * 5
).clip(0, 100).round(1)

# CGPA category
df['cgpa_band'] = pd.cut(
    df['cgpa'],
    bins=[0, 5.99, 6.99, 7.99, 8.99, 10],
    labels=['<6', '6-7', '7-8', '8-9', '9+']
)

print("  ✅ Added: skill_score, readiness_score, cgpa_band")
print(f"\n  Readiness Score Stats:\n{df['readiness_score'].describe()}")


# ─────────────────────────────────────────
# STEP 9: Validation Checks
# ─────────────────────────────────────────
print("\n" + "─" * 50)
print("STEP 9: VALIDATION")
print("─" * 50)

assert df['cgpa'].between(0, 10).all(),          "CGPA out of range!"
assert df['aptitude_score'].between(0, 100).all(), "Aptitude out of range!"
assert df['placed'].isin([0, 1]).all(),           "Invalid placement values!"
print("  ✅ All validation checks passed.")


# ─────────────────────────────────────────
# STEP 10: Save Cleaned Data
# ─────────────────────────────────────────
df.to_csv(OUTPUT_PATH, index=False)
print(f"\n✅ Cleaned data saved to: {OUTPUT_PATH}")
print(f"   Final shape: {df.shape[0]} rows × {df.shape[1]} columns")


# ─────────────────────────────────────────
# STEP 11: Quick Plots
# ─────────────────────────────────────────
fig, axes = plt.subplots(2, 3, figsize=(16, 10))
fig.suptitle("Placement Data — Cleaning Summary", fontsize=16, fontweight='bold')

# Placement distribution
df['placed'].value_counts().plot(kind='bar', ax=axes[0, 0],
    color=['#FF6B6B', '#4ECDC4'], edgecolor='black')
axes[0, 0].set_title("Placement Distribution")
axes[0, 0].set_xticklabels(['Not Placed', 'Placed'], rotation=0)
axes[0, 0].set_ylabel("Count")

# CGPA distribution
axes[0, 1].hist(df['cgpa'], bins=20, color='#45B7D1', edgecolor='black', alpha=0.7)
axes[0, 1].set_title("CGPA Distribution")
axes[0, 1].set_xlabel("CGPA")

# Skill score distribution
axes[0, 2].hist(df['skill_score'], bins=20, color='#96CEB4', edgecolor='black', alpha=0.7)
axes[0, 2].set_title("Skill Score Distribution")

# Branch distribution
df['branch'].value_counts().plot(kind='barh', ax=axes[1, 0], color='#FFEAA7')
axes[1, 0].set_title("Students per Branch")

# Readiness score by placement
df.boxplot(column='readiness_score', by='placed', ax=axes[1, 1])
axes[1, 1].set_title("Readiness Score by Placement")
axes[1, 1].set_xlabel("Placed (0=No, 1=Yes)")

# Package distribution (placed only)
placed_df = df[df['placed'] == 1]
axes[1, 2].hist(placed_df['package_lpa'], bins=20, color='#DDA0DD', edgecolor='black', alpha=0.7)
axes[1, 2].set_title("Package Distribution (Placed Students)")
axes[1, 2].set_xlabel("Package (LPA)")

plt.tight_layout()
plt.savefig("../charts/00_cleaning_summary.png", dpi=150, bbox_inches='tight')
plt.show()
print("\n✅ Chart saved: charts/00_cleaning_summary.png")

print("\n" + "=" * 60)
print("  DATA CLEANING COMPLETE")
print("=" * 60)
