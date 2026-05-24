"""
FILE: 01_data_cleaning.py
PROJECT: Placement Data Analysis & Prediction System
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os, warnings
warnings.filterwarnings('ignore')

# ── Absolute paths (works on any OS) ──────────────────────────
BASE    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA    = os.path.join(BASE, "data")
CHARTS  = os.path.join(BASE, "charts")
os.makedirs(DATA,   exist_ok=True)
os.makedirs(CHARTS, exist_ok=True)

RAW_CSV     = os.path.join(DATA, "placement_data.csv")
CLEANED_CSV = os.path.join(DATA, "placement_cleaned.csv")

# ── Generate Synthetic Dataset ─────────────────────────────────
def generate_dataset(n=500):
    np.random.seed(42)
    branches   = ['CSE','IT','ECE','Mech','Civil','MBA-Finance','MBA-HR','MCA']
    bwts       = [0.25,0.20,0.18,0.15,0.10,0.05,0.04,0.03]
    degrees    = ['B.Tech','BCA','MCA','MBA']
    genders    = ['Male','Female']
    ctypes     = ['MNC','IT','Startup','PSU']

    d = {
        'student_id':           range(1, n+1),
        'gender':               np.random.choice(genders, n),
        'age':                  np.random.randint(20, 24, n),
        'degree':               np.random.choice(degrees, n, p=[0.70,0.10,0.12,0.08]),
        'branch':               np.random.choice(branches, n, p=bwts),
        'cgpa':                 np.round(np.random.normal(7.5,1.0,n).clip(4.5,10.0),2),
        'backlogs':             np.random.choice([0,1,2,3,4], n, p=[0.55,0.22,0.12,0.07,0.04]),
        'internships':          np.random.choice([0,1,2,3], n, p=[0.30,0.40,0.22,0.08]),
        'certifications':       np.random.choice([0,1,2,3,4,5], n, p=[0.15,0.25,0.28,0.18,0.09,0.05]),
        'coding_skills':        np.random.randint(3,11,n),
        'communication_skills': np.random.randint(3,11,n),
        'aptitude_score':       np.random.randint(40,101,n),
        'projects':             np.random.choice([0,1,2,3,4,5], n, p=[0.10,0.25,0.30,0.20,0.10,0.05]),
    }
    df = pd.DataFrame(d)

    score = (df['cgpa']*0.30 + df['coding_skills']*0.25 +
             df['communication_skills']*0.15 + df['aptitude_score']/100*15 +
             df['internships']*3 + df['certifications']*1.5 - df['backlogs']*4)
    prob = 1/(1+np.exp(-(score-12)/2))
    df['placed'] = (np.random.random(n) < prob).astype(int)
    df['company_type'] = None
    df['package_lpa']  = 0.0

    pm = df['placed']==1
    np_  = pm.sum()
    df.loc[pm,'company_type'] = np.random.choice(ctypes, np_, p=[0.35,0.40,0.15,0.10])
    base = df.loc[pm,'cgpa']*1.2 + np.random.normal(0,1,np_)
    for ct, mult, lo, hi in [('MNC',1.5,5,22),('IT',1.1,3,15),('Startup',0.9,3,12),('PSU',0.8,3,10)]:
        mask = pm & (df['company_type']==ct)
        df.loc[mask,'package_lpa'] = (base[mask]*mult).clip(lo,hi)
    df['package_lpa'] = df['package_lpa'].round(2)
    return df

print("="*55)
print("  DATA CLEANING & PREPROCESSING")
print("="*55)

if os.path.exists(RAW_CSV):
    df = pd.read_csv(RAW_CSV)
    print(f"✅ Loaded: {RAW_CSV}")
else:
    print("⚠️  No CSV found — generating synthetic dataset…")
    df = generate_dataset(500)
    df.to_csv(RAW_CSV, index=False)
    print(f"✅ Saved synthetic data → {RAW_CSV}")

print(f"\n   Shape: {df.shape[0]} rows × {df.shape[1]} cols")

# Duplicates
before = len(df); df.drop_duplicates(inplace=True)
print(f"\n✅ Removed {before-len(df)} duplicates")

# Nulls
for col in ['certifications','package_lpa']:
    if col in df and df[col].isnull().any():
        df[col].fillna(df[col].median(), inplace=True)
for col in ['company_type']:
    if col in df and df[col].isnull().any():
        df[col].fillna(df[col].mode()[0], inplace=True)
print("✅ Nulls handled")

# Outlier capping
for col in ['cgpa','aptitude_score','package_lpa','coding_skills']:
    Q1,Q3 = df[col].quantile(0.25), df[col].quantile(0.75)
    IQR   = Q3-Q1
    df[col] = df[col].clip(Q1-1.5*IQR, Q3+1.5*IQR)
print("✅ Outliers capped")

# Feature engineering
df['skill_score']     = (df['coding_skills']*0.4 + df['communication_skills']*0.3 + df['aptitude_score']/10*0.3).round(2)
df['readiness_score'] = (df['cgpa']*4 + df['internships']*5 + df['certifications']*2 + df['skill_score']*3 - df['backlogs']*5).clip(0,100).round(1)
df['cgpa_band']       = pd.cut(df['cgpa'],bins=[0,5.99,6.99,7.99,8.99,10],labels=['<6','6-7','7-8','8-9','9+'])
print("✅ Features engineered: skill_score, readiness_score, cgpa_band")

df.to_csv(CLEANED_CSV, index=False)
print(f"\n✅ Cleaned data saved → {CLEANED_CSV}")
print(f"   Final shape: {df.shape[0]} rows × {df.shape[1]} cols")

# Quick chart
fig, axes = plt.subplots(2,3,figsize=(15,9))
fig.suptitle("Data Cleaning Summary",fontsize=15,fontweight='bold')
df['placed'].value_counts().plot(kind='bar',ax=axes[0,0],color=['#FF6B6B','#4ECDC4'],edgecolor='black')
axes[0,0].set_title("Placement Distribution"); axes[0,0].set_xticklabels(['Not Placed','Placed'],rotation=0)
axes[0,1].hist(df['cgpa'],bins=20,color='#45B7D1',edgecolor='black',alpha=0.8); axes[0,1].set_title("CGPA Distribution")
axes[0,2].hist(df['skill_score'],bins=20,color='#96CEB4',edgecolor='black',alpha=0.8); axes[0,2].set_title("Skill Score Distribution")
df['branch'].value_counts().plot(kind='barh',ax=axes[1,0],color='#FFEAA7'); axes[1,0].set_title("Students per Branch")
df.boxplot(column='readiness_score',by='placed',ax=axes[1,1]); axes[1,1].set_title("Readiness by Placement")
placed = df[df['placed']==1]
axes[1,2].hist(placed['package_lpa'],bins=20,color='#DDA0DD',edgecolor='black',alpha=0.8); axes[1,2].set_title("Package Distribution")
plt.tight_layout()
out = os.path.join(CHARTS,"00_cleaning_summary.png")
plt.savefig(out,dpi=120,bbox_inches='tight'); plt.show()
print(f"✅ Chart saved → {out}")
print("\n✅ DATA CLEANING COMPLETE")
