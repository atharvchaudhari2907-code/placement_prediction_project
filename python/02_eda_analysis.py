"""
FILE: 02_eda_analysis.py
PROJECT: Placement Data Analysis & Prediction System
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os, warnings
warnings.filterwarnings('ignore')

sns.set_theme(style="whitegrid")

BASE    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA    = os.path.join(BASE, "data")
CHARTS  = os.path.join(BASE, "charts")
CLEAN   = os.path.join(DATA, "placement_cleaned.csv")
os.makedirs(CHARTS, exist_ok=True)

print("="*55); print("  EXPLORATORY DATA ANALYSIS"); print("="*55)

if not os.path.exists(CLEAN):
    print("⚠️  Run python\\01_data_cleaning.py first!"); raise SystemExit

df        = pd.read_csv(CLEAN)
placed    = df[df['placed']==1]
not_p     = df[df['placed']==0]
print(f"✅ Loaded {len(df)} records | Placement rate: {df['placed'].mean()*100:.1f}%")

def save(name):
    p = os.path.join(CHARTS, name)
    plt.savefig(p, dpi=120, bbox_inches='tight')
    plt.show()
    print(f"✅ Saved: {p}")

# Chart 1 – Placement Distribution
fig,(a1,a2)=plt.subplots(1,2,figsize=(13,5))
fig.suptitle("Chart 1 — Placement Distribution",fontsize=14,fontweight='bold')
a1.pie([len(placed),len(not_p)],labels=['Placed','Not Placed'],colors=['#2ECC71','#E74C3C'],
       autopct='%1.1f%%',startangle=140,shadow=True)
a1.set_title("Placement Share")
df['placed'].map({1:'Placed',0:'Not Placed'}).value_counts().plot(kind='bar',ax=a2,color=['#E74C3C','#2ECC71'],edgecolor='black',width=0.5)
a2.set_title("Count"); a2.set_xticklabels(a2.get_xticklabels(),rotation=0)
plt.tight_layout(); save("01_placement_distribution.png")

# Chart 2 – Branch-wise placement rate
bs = df.groupby('branch').agg(total=('placed','count'),placed=('placed','sum')).reset_index()
bs['pct']=(bs['placed']/bs['total']*100).round(1); bs=bs.sort_values('pct')
fig,ax=plt.subplots(figsize=(11,6))
ax.barh(bs['branch'],bs['pct'],color=plt.cm.RdYlGn(bs['pct']/100),edgecolor='black',height=0.6)
ax.axvline(bs['pct'].mean(),color='navy',linestyle='--',linewidth=2,label=f"Avg {bs['pct'].mean():.1f}%")
ax.set_xlabel("Placement Rate (%)"); ax.set_title("Chart 2 — Branch-Wise Placement Rate",fontweight='bold'); ax.legend()
for bar,v in zip(ax.patches,bs['pct']): ax.text(v+0.5,bar.get_y()+bar.get_height()/2,f"{v}%",va='center',fontweight='bold')
plt.tight_layout(); save("02_branch_placement_rate.png")

# Chart 3 – CGPA Analysis
fig,(a1,a2)=plt.subplots(1,2,figsize=(13,5))
fig.suptitle("Chart 3 — CGPA Analysis",fontsize=14,fontweight='bold')
df['Status']=df['placed'].map({1:'Placed',0:'Not Placed'})
sns.boxplot(data=df,x='Status',y='cgpa',palette={'Placed':'#2ECC71','Not Placed':'#E74C3C'},ax=a1)
a1.set_title("CGPA by Placement")
cb=df.groupby('cgpa_band').agg(total=('placed','count'),placed=('placed','sum')).reset_index()
cb['pct']=(cb['placed']/cb['total']*100).round(1)
sns.barplot(data=cb,x='cgpa_band',y='pct',palette='YlGn',ax=a2)
a2.set_title("Placement % by CGPA Band"); a2.set_ylabel("Placement Rate (%)")
plt.tight_layout(); save("03_cgpa_analysis.png")

# Chart 4 – Coding Skills
fig,(a1,a2)=plt.subplots(1,2,figsize=(13,5))
fig.suptitle("Chart 4 — Coding Skills Impact",fontsize=14,fontweight='bold')
sd=df.groupby('coding_skills')['placed'].mean().reset_index(); sd['pct']=(sd['placed']*100).round(1)
a1.plot(sd['coding_skills'],sd['pct'],marker='o',linewidth=2,color='#3498DB',markersize=8)
a1.fill_between(sd['coding_skills'],sd['pct'],alpha=0.2,color='#3498DB')
a1.set_title("Coding Skill vs Placement %"); a1.set_xlabel("Coding Skill (1-10)"); a1.set_ylabel("Placement Rate (%)")
sns.violinplot(data=df,x='placed',y='coding_skills',palette={0:'#E74C3C',1:'#2ECC71'},ax=a2)
a2.set_title("Coding Skills Distribution"); a2.set_xticklabels(['Not Placed','Placed'])
plt.tight_layout(); save("04_coding_skills.png")

# Chart 5 – Internship Impact
idat=df.groupby('internships').agg(total=('placed','count'),placed=('placed','sum')).reset_index()
idat['pct']=(idat['placed']/idat['total']*100).round(1)
fig,(a1,a2)=plt.subplots(1,2,figsize=(13,5))
fig.suptitle("Chart 5 — Internship Impact",fontsize=14,fontweight='bold')
x=idat['internships']
a1.bar(x-0.2,idat['total'],0.4,label='Total',color='#BDC3C7')
a1.bar(x+0.2,idat['placed'],0.4,label='Placed',color='#27AE60')
a1.set_xlabel("Internships"); a1.set_title("Total vs Placed"); a1.legend()
a2.plot(idat['internships'],idat['pct'],marker='s',linewidth=2,color='#E74C3C',markersize=10)
a2.set_xlabel("Internships"); a2.set_ylabel("Placement Rate (%)"); a2.set_title("Internships vs Placement %")
for xi,yi in zip(idat['internships'],idat['pct']): a2.annotate(f"{yi}%",(xi,yi),xytext=(5,5),textcoords='offset points',fontweight='bold')
plt.tight_layout(); save("05_internship_impact.png")

# Chart 6 – Salary Distribution
fig,(a1,a2)=plt.subplots(1,2,figsize=(13,5))
fig.suptitle("Chart 6 — Salary Distribution",fontsize=14,fontweight='bold')
sns.histplot(placed['package_lpa'],bins=25,kde=True,color='#9B59B6',ax=a1,edgecolor='black')
a1.axvline(placed['package_lpa'].mean(),color='red',linestyle='--',label=f"Mean: {placed['package_lpa'].mean():.1f}")
a1.set_title("Package Distribution (Placed)"); a1.legend()
placed.groupby('branch')['package_lpa'].mean().sort_values(ascending=False).plot(kind='bar',ax=a2,color=sns.color_palette("plasma",8),edgecolor='black')
a2.set_title("Avg Package by Branch"); a2.set_xticklabels(a2.get_xticklabels(),rotation=45,ha='right')
plt.tight_layout(); save("06_salary_distribution.png")

# Chart 7 – Correlation Heatmap
num_cols=['cgpa','backlogs','internships','certifications','coding_skills',
          'communication_skills','aptitude_score','projects','placed','package_lpa','skill_score','readiness_score']
corr=df[num_cols].corr()
fig,ax=plt.subplots(figsize=(13,9))
sns.heatmap(corr,annot=True,fmt=".2f",cmap="RdYlGn",center=0,ax=ax,linewidths=0.5,annot_kws={'size':8})
ax.set_title("Chart 7 — Correlation Heatmap",fontsize=14,fontweight='bold')
plt.tight_layout(); save("07_correlation_heatmap.png")

# Chart 8 – Backlog Impact
bd=df.groupby('backlogs')['placed'].mean().reset_index(); bd['pct']=(bd['placed']*100).round(1)
fig,ax=plt.subplots(figsize=(9,5))
bars=ax.bar(bd['backlogs'],bd['pct'],color=['#27AE60','#F39C12','#E67E22','#E74C3C','#C0392B'],edgecolor='black',width=0.6)
ax.set_title("Chart 8 — Backlog Count vs Placement Rate",fontsize=13,fontweight='bold')
ax.set_xlabel("Backlogs"); ax.set_ylabel("Placement Rate (%)")
for bar,v in zip(bars,bd['pct']): ax.text(bar.get_x()+bar.get_width()/2,bar.get_height()+0.5,f"{v}%",ha='center',fontweight='bold')
plt.tight_layout(); save("08_backlog_impact.png")

# Chart 9 – CGPA vs Package Scatter
fig,ax=plt.subplots(figsize=(11,6))
sc=ax.scatter(placed['cgpa'],placed['package_lpa'],c=placed['coding_skills'],cmap='plasma',s=60,alpha=0.7,edgecolors='black',linewidth=0.3)
plt.colorbar(sc,ax=ax,label='Coding Skills')
z=np.polyfit(placed['cgpa'],placed['package_lpa'],1); p=np.poly1d(z)
xl=np.linspace(placed['cgpa'].min(),placed['cgpa'].max(),100)
ax.plot(xl,p(xl),'r--',linewidth=2,label='Trend')
ax.set_xlabel("CGPA"); ax.set_ylabel("Package (LPA)"); ax.legend()
ax.set_title("Chart 9 — CGPA vs Package (Colored by Coding Skills)",fontsize=13,fontweight='bold')
plt.tight_layout(); save("09_cgpa_vs_package.png")

print("\n"+("="*55))
print(f"  Placement Rate   : {df['placed'].mean()*100:.1f}%")
print(f"  Avg CGPA Placed  : {placed['cgpa'].mean():.2f}")
print(f"  Avg Package      : {placed['package_lpa'].mean():.2f} LPA")
print(f"  Best Branch      : {df.groupby('branch')['placed'].mean().idxmax()}")
print("  ✅ EDA COMPLETE — charts saved in /charts/")
