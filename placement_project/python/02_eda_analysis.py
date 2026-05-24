"""
============================================================
FILE: 02_eda_analysis.py
PROJECT: Placement Data Analysis & Prediction System
DESCRIPTION: Full Exploratory Data Analysis with 15+ Charts
============================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import os
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────
# CONFIG & STYLE
# ─────────────────────────────────────────
sns.set_theme(style="whitegrid", palette="husl")
plt.rcParams.update({
    'figure.facecolor': 'white',
    'axes.facecolor':   '#F8F9FA',
    'font.family':      'DejaVu Sans',
    'axes.titlesize':   13,
    'axes.titleweight': 'bold'
})

DATA_PATH   = "../data/placement_cleaned.csv"
CHARTS_DIR  = "../charts"
os.makedirs(CHARTS_DIR, exist_ok=True)

# ─────────────────────────────────────────
# Load Data
# ─────────────────────────────────────────
print("=" * 60)
print("  EXPLORATORY DATA ANALYSIS")
print("=" * 60)

try:
    df = pd.read_csv(DATA_PATH)
    print(f"\n✅ Loaded cleaned data: {df.shape}")
except FileNotFoundError:
    print("⚠️  Run 01_data_cleaning.py first!")
    raise

placed    = df[df['placed'] == 1]
not_placed = df[df['placed'] == 0]

print(f"\n  Placed     : {len(placed)} ({len(placed)/len(df)*100:.1f}%)")
print(f"  Not Placed : {len(not_placed)} ({len(not_placed)/len(df)*100:.1f}%)")


# ─────────────────────────────────────────
# CHART 1: Placement Distribution (Pie + Bar)
# INSIGHT: Overall placement rate overview
# ─────────────────────────────────────────
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle("Chart 1 — Placement Distribution", fontsize=15, fontweight='bold')

labels  = ['Placed', 'Not Placed']
sizes   = [len(placed), len(not_placed)]
colors  = ['#2ECC71', '#E74C3C']
explode = (0.05, 0)

ax1.pie(sizes, labels=labels, colors=colors, explode=explode,
        autopct='%1.1f%%', startangle=140, shadow=True,
        textprops={'fontsize': 12})
ax1.set_title("Placement Share")

df['placed'].map({1: 'Placed', 0: 'Not Placed'}).value_counts().plot(
    kind='bar', ax=ax2, color=colors[::-1], edgecolor='black', width=0.5)
ax2.set_title("Count Comparison")
ax2.set_ylabel("Number of Students")
ax2.set_xticklabels(['Not Placed', 'Placed'], rotation=0)
for bar in ax2.patches:
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 3,
             str(int(bar.get_height())), ha='center', va='bottom', fontweight='bold')

plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/01_placement_distribution.png", dpi=150, bbox_inches='tight')
plt.show()
print("✅ Chart 1 saved")


# ─────────────────────────────────────────
# CHART 2: Branch-Wise Placement Rate
# INSIGHT: CSE/IT highest, Civil/Mech lowest
# ─────────────────────────────────────────
branch_stats = df.groupby('branch').agg(
    total=('placed', 'count'),
    placed_count=('placed', 'sum')
).reset_index()
branch_stats['pct'] = (branch_stats['placed_count'] / branch_stats['total'] * 100).round(1)
branch_stats = branch_stats.sort_values('pct', ascending=True)

fig, ax = plt.subplots(figsize=(12, 7))
fig.suptitle("Chart 2 — Branch-Wise Placement Rate", fontsize=15, fontweight='bold')

bars = ax.barh(branch_stats['branch'], branch_stats['pct'],
               color=plt.cm.RdYlGn(branch_stats['pct'] / 100),
               edgecolor='black', height=0.6)
ax.set_xlabel("Placement Rate (%)")
ax.axvline(branch_stats['pct'].mean(), color='navy', linestyle='--',
           linewidth=2, label=f"Avg: {branch_stats['pct'].mean():.1f}%")
ax.legend()
for bar, val in zip(bars, branch_stats['pct']):
    ax.text(val + 0.5, bar.get_y() + bar.get_height()/2,
            f"{val}%", va='center', fontweight='bold')

plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/02_branch_placement_rate.png", dpi=150, bbox_inches='tight')
plt.show()
print("✅ Chart 2 saved")


# ─────────────────────────────────────────
# CHART 3: CGPA vs Placement (Boxplot)
# INSIGHT: Placed students have higher CGPA
# ─────────────────────────────────────────
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle("Chart 3 — CGPA Analysis", fontsize=15, fontweight='bold')

df['Placement Status'] = df['placed'].map({1: 'Placed', 0: 'Not Placed'})
sns.boxplot(data=df, x='Placement Status', y='cgpa',
            palette={'Placed': '#2ECC71', 'Not Placed': '#E74C3C'}, ax=ax1)
ax1.set_title("CGPA Distribution by Placement")
ax1.set_ylabel("CGPA")

# CGPA band vs placement %
cgpa_band_analysis = df.groupby('cgpa_band').agg(
    total=('placed', 'count'), placed=('placed', 'sum')
).reset_index()
cgpa_band_analysis['pct'] = (cgpa_band_analysis['placed'] / cgpa_band_analysis['total'] * 100).round(1)
sns.barplot(data=cgpa_band_analysis, x='cgpa_band', y='pct',
            palette='YlGn', ax=ax2)
ax2.set_title("Placement % by CGPA Band")
ax2.set_xlabel("CGPA Band")
ax2.set_ylabel("Placement Rate (%)")
for bar, val in zip(ax2.patches, cgpa_band_analysis['pct']):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
             f"{val}%", ha='center', fontsize=10)

plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/03_cgpa_analysis.png", dpi=150, bbox_inches='tight')
plt.show()
print("✅ Chart 3 saved")


# ─────────────────────────────────────────
# CHART 4: Coding Skills vs Placement
# INSIGHT: Coding skills > 7 dramatically boosts placement
# ─────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle("Chart 4 — Coding Skills Impact", fontsize=15, fontweight='bold')

skill_data = df.groupby('coding_skills')['placed'].mean().reset_index()
skill_data['placement_pct'] = (skill_data['placed'] * 100).round(1)
axes[0].plot(skill_data['coding_skills'], skill_data['placement_pct'],
             marker='o', linewidth=2, color='#3498DB', markersize=8)
axes[0].fill_between(skill_data['coding_skills'], skill_data['placement_pct'],
                     alpha=0.2, color='#3498DB')
axes[0].set_title("Coding Skill Rating vs Placement %")
axes[0].set_xlabel("Coding Skill (1-10)")
axes[0].set_ylabel("Placement Rate (%)")
axes[0].set_xticks(range(1, 11))

sns.violinplot(data=df, x='placed', y='coding_skills',
               palette={0: '#E74C3C', 1: '#2ECC71'}, ax=axes[1])
axes[1].set_title("Coding Skills Distribution")
axes[1].set_xticklabels(['Not Placed', 'Placed'])

plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/04_coding_skills.png", dpi=150, bbox_inches='tight')
plt.show()
print("✅ Chart 4 saved")


# ─────────────────────────────────────────
# CHART 5: Internship Impact
# INSIGHT: 2+ internships → >80% placement rate
# ─────────────────────────────────────────
intern_data = df.groupby('internships').agg(
    total=('placed', 'count'),
    placed=('placed', 'sum'),
    avg_pkg=('package_lpa', lambda x: x[df.loc[x.index, 'placed'] == 1].mean())
).reset_index()
intern_data['pct'] = (intern_data['placed'] / intern_data['total'] * 100).round(1)

fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle("Chart 5 — Internship Impact", fontsize=15, fontweight='bold')

x = intern_data['internships']
axes[0].bar(x - 0.2, intern_data['total'], 0.4, label='Total', color='#BDC3C7')
axes[0].bar(x + 0.2, intern_data['placed'], 0.4, label='Placed', color='#27AE60')
axes[0].set_xlabel("Number of Internships")
axes[0].set_ylabel("Students")
axes[0].set_title("Total vs Placed by Internships")
axes[0].legend()
axes[0].set_xticks(x)

axes[1].plot(intern_data['internships'], intern_data['pct'],
             marker='s', linewidth=2, color='#E74C3C', markersize=10)
axes[1].set_xlabel("Number of Internships")
axes[1].set_ylabel("Placement Rate (%)")
axes[1].set_title("Internship Count vs Placement %")
for i, (xi, yi) in enumerate(zip(intern_data['internships'], intern_data['pct'])):
    axes[1].annotate(f"{yi}%", (xi, yi), textcoords="offset points",
                     xytext=(5, 5), fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/05_internship_impact.png", dpi=150, bbox_inches='tight')
plt.show()
print("✅ Chart 5 saved")


# ─────────────────────────────────────────
# CHART 6: Salary Distribution
# INSIGHT: Most packages cluster between 4-10 LPA
# ─────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle("Chart 6 — Salary Distribution", fontsize=15, fontweight='bold')

sns.histplot(placed['package_lpa'], bins=25, kde=True,
             color='#9B59B6', ax=axes[0], edgecolor='black')
axes[0].set_title("Package Distribution (Placed Students)")
axes[0].set_xlabel("Package (LPA)")
axes[0].axvline(placed['package_lpa'].mean(), color='red', linestyle='--',
                label=f"Mean: {placed['package_lpa'].mean():.1f}")
axes[0].legend()

branch_pkg = placed.groupby('branch')['package_lpa'].mean().sort_values(ascending=False)
branch_pkg.plot(kind='bar', ax=axes[1], color=sns.color_palette("plasma", len(branch_pkg)),
                edgecolor='black')
axes[1].set_title("Average Package by Branch")
axes[1].set_ylabel("Average Package (LPA)")
axes[1].set_xticklabels(axes[1].get_xticklabels(), rotation=45, ha='right')

plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/06_salary_distribution.png", dpi=150, bbox_inches='tight')
plt.show()
print("✅ Chart 6 saved")


# ─────────────────────────────────────────
# CHART 7: Correlation Heatmap
# INSIGHT: CGPA, coding skills, internships highly correlated with placement
# ─────────────────────────────────────────
numeric_cols = ['cgpa', 'backlogs', 'internships', 'certifications',
                'coding_skills', 'communication_skills', 'aptitude_score',
                'projects', 'placed', 'package_lpa', 'skill_score', 'readiness_score']
corr = df[numeric_cols].corr()

fig, ax = plt.subplots(figsize=(14, 10))
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="RdYlGn",
            center=0, ax=ax, linewidths=0.5, cbar_kws={'shrink': 0.8},
            annot_kws={'size': 9})
ax.set_title("Chart 7 — Feature Correlation Heatmap", fontsize=15, fontweight='bold')
plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/07_correlation_heatmap.png", dpi=150, bbox_inches='tight')
plt.show()
print("✅ Chart 7 saved")


# ─────────────────────────────────────────
# CHART 8: Backlog Impact
# ─────────────────────────────────────────
backlog_data = df.groupby('backlogs')['placed'].mean().reset_index()
backlog_data['pct'] = (backlog_data['placed'] * 100).round(1)

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.bar(backlog_data['backlogs'], backlog_data['pct'],
              color=['#27AE60', '#F39C12', '#E67E22', '#E74C3C', '#C0392B'],
              edgecolor='black', width=0.6)
ax.set_title("Chart 8 — Backlog Count vs Placement Rate", fontsize=14, fontweight='bold')
ax.set_xlabel("Number of Backlogs")
ax.set_ylabel("Placement Rate (%)")
for bar, val in zip(bars, backlog_data['pct']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
            f"{val}%", ha='center', fontweight='bold')
plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/08_backlog_impact.png", dpi=150, bbox_inches='tight')
plt.show()
print("✅ Chart 8 saved")


# ─────────────────────────────────────────
# CHART 9: Gender Analysis
# ─────────────────────────────────────────
gender_data = df.groupby(['gender', 'placed']).size().reset_index(name='count')
gender_pivot = gender_data.pivot(index='gender', columns='placed', values='count').fillna(0)
gender_pivot.columns = ['Not Placed', 'Placed']

fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle("Chart 9 — Gender-Based Analysis", fontsize=15, fontweight='bold')

gender_pivot.plot(kind='bar', ax=axes[0], color=['#E74C3C', '#2ECC71'],
                  edgecolor='black', width=0.5)
axes[0].set_title("Placement by Gender")
axes[0].set_ylabel("Count")
axes[0].set_xticklabels(['Female', 'Male'], rotation=0)
axes[0].legend()

gender_pkg = placed.groupby('gender')['package_lpa'].agg(['mean', 'max']).reset_index()
x = np.arange(len(gender_pkg))
axes[1].bar(x - 0.2, gender_pkg['mean'], 0.35, label='Avg Package', color='#3498DB')
axes[1].bar(x + 0.2, gender_pkg['max'], 0.35, label='Max Package', color='#E74C3C')
axes[1].set_title("Package Comparison by Gender")
axes[1].set_ylabel("Package (LPA)")
axes[1].set_xticks(x)
axes[1].set_xticklabels(gender_pkg['gender'])
axes[1].legend()

plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/09_gender_analysis.png", dpi=150, bbox_inches='tight')
plt.show()
print("✅ Chart 9 saved")


# ─────────────────────────────────────────
# CHART 10: Company Type Analysis
# ─────────────────────────────────────────
company_data = placed.groupby('company_type').agg(
    count=('student_id', 'count'),
    avg_pkg=('package_lpa', 'mean'),
    max_pkg=('package_lpa', 'max')
).reset_index().sort_values('avg_pkg', ascending=False)

fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle("Chart 10 — Company Type Analysis", fontsize=15, fontweight='bold')

axes[0].pie(company_data['count'], labels=company_data['company_type'],
            autopct='%1.1f%%', colors=sns.color_palette("Set2"),
            startangle=90, shadow=True)
axes[0].set_title("Hiring Share by Company Type")

sns.barplot(data=company_data, x='company_type', y='avg_pkg',
            palette='Set1', ax=axes[1])
axes[1].set_title("Average Package by Company Type")
axes[1].set_ylabel("Average Package (LPA)")
axes[1].set_xlabel("Company Type")

plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/10_company_analysis.png", dpi=150, bbox_inches='tight')
plt.show()
print("✅ Chart 10 saved")


# ─────────────────────────────────────────
# CHART 11: Pairplot (Key Features)
# ─────────────────────────────────────────
pair_cols = ['cgpa', 'coding_skills', 'aptitude_score', 'internships', 'placed']
pair_df = df[pair_cols].copy()
pair_df['placed'] = pair_df['placed'].map({1: 'Placed', 0: 'Not Placed'})

pairplot = sns.pairplot(pair_df, hue='placed', plot_kws={'alpha': 0.5},
                         palette={'Placed': '#2ECC71', 'Not Placed': '#E74C3C'})
pairplot.fig.suptitle("Chart 11 — Pairplot of Key Features", y=1.01,
                       fontsize=15, fontweight='bold')
pairplot.savefig(f"{CHARTS_DIR}/11_pairplot.png", dpi=120, bbox_inches='tight')
plt.show()
print("✅ Chart 11 saved")


# ─────────────────────────────────────────
# CHART 12: CGPA vs Package Scatter
# INSIGHT: CGPA > 8 with coding > 7 → packages above 10 LPA
# ─────────────────────────────────────────
fig, ax = plt.subplots(figsize=(12, 7))
scatter = ax.scatter(placed['cgpa'], placed['package_lpa'],
                     c=placed['coding_skills'], cmap='plasma',
                     s=60, alpha=0.7, edgecolors='black', linewidth=0.3)
plt.colorbar(scatter, ax=ax, label='Coding Skills')
ax.set_xlabel("CGPA", fontsize=12)
ax.set_ylabel("Package (LPA)", fontsize=12)
ax.set_title("Chart 12 — CGPA vs Package (Colored by Coding Skills)",
             fontsize=14, fontweight='bold')

z = np.polyfit(placed['cgpa'], placed['package_lpa'], 1)
p = np.poly1d(z)
x_line = np.linspace(placed['cgpa'].min(), placed['cgpa'].max(), 100)
ax.plot(x_line, p(x_line), 'r--', linewidth=2, label='Trend Line')
ax.legend()

plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/12_cgpa_vs_package.png", dpi=150, bbox_inches='tight')
plt.show()
print("✅ Chart 12 saved")


# ─────────────────────────────────────────
# Summary Print
# ─────────────────────────────────────────
print("\n" + "=" * 60)
print("  EDA SUMMARY STATISTICS")
print("=" * 60)
print(f"\n  Total Students      : {len(df)}")
print(f"  Placement Rate      : {df['placed'].mean()*100:.1f}%")
print(f"  Avg CGPA (Placed)   : {placed['cgpa'].mean():.2f}")
print(f"  Avg CGPA (Not Plcd) : {not_placed['cgpa'].mean():.2f}")
print(f"  Avg Package (LPA)   : {placed['package_lpa'].mean():.2f}")
print(f"  Highest Package     : {placed['package_lpa'].max():.2f} LPA")
print(f"  Best Branch         : {df.groupby('branch')['placed'].mean().idxmax()}")
print(f"\n  Top Correlated with Placement:")
corr_placed = df[numeric_cols].corr()['placed'].abs().sort_values(ascending=False)
print(corr_placed.drop('placed').head(7).to_string())

print("\n✅ EDA COMPLETE — All charts saved in ../charts/")
