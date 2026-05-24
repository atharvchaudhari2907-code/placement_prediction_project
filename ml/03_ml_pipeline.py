"""
FILE: 03_ml_pipeline.py
PROJECT: Placement Data Analysis & Prediction System
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import joblib, os, warnings
warnings.filterwarnings('ignore')

from sklearn.model_selection  import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing    import LabelEncoder, StandardScaler
from sklearn.linear_model     import LogisticRegression
from sklearn.tree             import DecisionTreeClassifier
from sklearn.ensemble         import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics          import (accuracy_score, classification_report,
                                       confusion_matrix, roc_auc_score,
                                       roc_curve, ConfusionMatrixDisplay)

# ── Absolute paths ─────────────────────────────────────────────
BASE    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA    = os.path.join(BASE, "data")
MODELS  = os.path.join(BASE, "models")
CHARTS  = os.path.join(BASE, "charts")
CLEAN   = os.path.join(DATA, "placement_cleaned.csv")
os.makedirs(MODELS, exist_ok=True)
os.makedirs(CHARTS, exist_ok=True)

print("="*55); print("  MACHINE LEARNING PIPELINE"); print("="*55)

# ── Load or auto-generate data ─────────────────────────────────
if not os.path.exists(CLEAN):
    print("⚠️  Cleaned data not found — generating now…")
    import sys
    sys.path.insert(0, os.path.join(BASE, "python"))
    import importlib.util
    spec = importlib.util.spec_from_file_location("cleaning",
               os.path.join(BASE,"python","01_data_cleaning.py"))
    mod  = importlib.util.load_from_spec(spec)   # will run the script
    # Fallback: generate inline
    np.random.seed(42); n=500
    branches=['CSE','IT','ECE','Mech','Civil','MBA-Finance','MBA-HR','MCA']
    bwts=[0.25,0.20,0.18,0.15,0.10,0.05,0.04,0.03]
    d={'student_id':range(1,n+1),'gender':np.random.choice(['Male','Female'],n),
       'age':np.random.randint(20,24,n),'degree':np.random.choice(['B.Tech','BCA','MCA','MBA'],n,p=[0.70,0.10,0.12,0.08]),
       'branch':np.random.choice(branches,n,p=bwts),'cgpa':np.round(np.random.normal(7.5,1.0,n).clip(4.5,10.0),2),
       'backlogs':np.random.choice([0,1,2,3,4],n,p=[0.55,0.22,0.12,0.07,0.04]),
       'internships':np.random.choice([0,1,2,3],n,p=[0.30,0.40,0.22,0.08]),
       'certifications':np.random.choice([0,1,2,3,4,5],n,p=[0.15,0.25,0.28,0.18,0.09,0.05]),
       'coding_skills':np.random.randint(3,11,n),'communication_skills':np.random.randint(3,11,n),
       'aptitude_score':np.random.randint(40,101,n),'projects':np.random.choice([0,1,2,3,4,5],n,p=[0.10,0.25,0.30,0.20,0.10,0.05])}
    df=pd.DataFrame(d)
    sc=df['cgpa']*0.30+df['coding_skills']*0.25+df['communication_skills']*0.15+df['aptitude_score']/100*15+df['internships']*3+df['certifications']*1.5-df['backlogs']*4
    pr=1/(1+np.exp(-(sc-12)/2)); df['placed']=(np.random.random(n)<pr).astype(int)
    df['company_type']=None; df['package_lpa']=0.0
    pm=df['placed']==1; np_=pm.sum()
    df.loc[pm,'company_type']=np.random.choice(['MNC','IT','Startup','PSU'],np_,p=[0.35,0.40,0.15,0.10])
    base=df.loc[pm,'cgpa']*1.2+np.random.normal(0,1,np_)
    for ct,mult,lo,hi in [('MNC',1.5,5,22),('IT',1.1,3,15),('Startup',0.9,3,12),('PSU',0.8,3,10)]:
        mask=pm&(df['company_type']==ct); df.loc[mask,'package_lpa']=(base[mask]*mult).clip(lo,hi)
    df['package_lpa']=df['package_lpa'].round(2)
    df['skill_score']=(df['coding_skills']*0.4+df['communication_skills']*0.3+df['aptitude_score']/10*0.3).round(2)
    df['readiness_score']=(df['cgpa']*4+df['internships']*5+df['certifications']*2+df['skill_score']*3-df['backlogs']*5).clip(0,100).round(1)
    os.makedirs(DATA,exist_ok=True); df.to_csv(CLEAN,index=False)
    print(f"✅ Generated & saved data → {CLEAN}")
else:
    df = pd.read_csv(CLEAN)

print(f"✅ Data loaded: {df.shape}  |  Placement rate: {df['placed'].mean()*100:.1f}%")

# ── Features ───────────────────────────────────────────────────
FEATURES=['gender','age','degree','branch','cgpa','backlogs','internships',
          'certifications','coding_skills','communication_skills','aptitude_score',
          'projects','skill_score','readiness_score']
TARGET='placed'
df_ml=df[FEATURES+[TARGET]].copy()

# ── Encoding ───────────────────────────────────────────────────
le_dict={}
for col in ['gender','degree','branch']:
    le=LabelEncoder(); df_ml[col]=le.fit_transform(df_ml[col].astype(str)); le_dict[col]=le
joblib.dump(le_dict, os.path.join(MODELS,"label_encoders.pkl"))
print("✅ Label encoding done")

# ── Split ──────────────────────────────────────────────────────
X=df_ml.drop(TARGET,axis=1); y=df_ml[TARGET]
X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=0.2,random_state=42,stratify=y)
scaler=StandardScaler(); X_tr_sc=scaler.fit_transform(X_train); X_te_sc=scaler.transform(X_test)
joblib.dump(scaler, os.path.join(MODELS,"scaler.pkl"))
print(f"✅ Split: Train={len(X_train)} | Test={len(X_test)}")

# ── Models ─────────────────────────────────────────────────────
models={
    "Logistic Regression": LogisticRegression(max_iter=1000,random_state=42),
    "Decision Tree":       DecisionTreeClassifier(max_depth=6,random_state=42),
    "Random Forest":       RandomForestClassifier(n_estimators=200,max_depth=10,random_state=42,n_jobs=-1),
    "Gradient Boosting":   GradientBoostingClassifier(n_estimators=200,learning_rate=0.1,max_depth=4,random_state=42),
}
try:
    from xgboost import XGBClassifier
    models["XGBoost"]=XGBClassifier(n_estimators=200,learning_rate=0.1,max_depth=4,
                                     use_label_encoder=False,eval_metric='logloss',random_state=42)
except ImportError:
    pass

cv=StratifiedKFold(n_splits=5,shuffle=True,random_state=42)
results={}

for name,model in models.items():
    print(f"\n  Training {name}…")
    Xtr=X_tr_sc if "Logistic" in name else X_train
    Xte=X_te_sc if "Logistic" in name else X_test
    model.fit(Xtr,y_train)
    yp=model.predict(Xte); yprob=model.predict_proba(Xte)[:,1]
    acc=accuracy_score(y_test,yp); auc=roc_auc_score(y_test,yprob)
    cvs=cross_val_score(model,Xtr,y_train,cv=cv,scoring='accuracy',n_jobs=-1)
    results[name]={"model":model,"accuracy":acc,"auc":auc,"cv_mean":cvs.mean(),"cv_std":cvs.std(),"yp":yp,"yprob":yprob}
    print(f"    Accuracy: {acc*100:.2f}%  |  AUC: {auc:.4f}  |  CV: {cvs.mean()*100:.2f}%±{cvs.std()*100:.2f}%")
    print(classification_report(y_test,yp,target_names=['Not Placed','Placed']))

# ── Save best model ────────────────────────────────────────────
best=max(results,key=lambda k:results[k]['accuracy'])
joblib.dump(results[best]["model"], os.path.join(MODELS,"best_model.pkl"))
joblib.dump(list(X.columns),        os.path.join(MODELS,"feature_names.pkl"))
print(f"\n✅ Best model: {best} ({results[best]['accuracy']*100:.2f}%) saved → {MODELS}")

# ── Chart: Model Comparison ────────────────────────────────────
fig,(a1,a2)=plt.subplots(1,2,figsize=(13,5))
fig.suptitle("Model Performance Comparison",fontsize=14,fontweight='bold')
names=list(results.keys()); accs=[results[m]['accuracy']*100 for m in names]; aucs=[results[m]['auc'] for m in names]
colors=['#3498DB','#E67E22','#2ECC71','#9B59B6','#E74C3C'][:len(names)]
bars=a1.bar(names,accs,color=colors,edgecolor='black',width=0.6)
a1.set_ylim(50,100); a1.set_title("Test Accuracy (%)"); a1.set_xticklabels(names,rotation=20,ha='right')
for bar,v in zip(bars,accs): a1.text(bar.get_x()+bar.get_width()/2,bar.get_height()+0.3,f"{v:.1f}%",ha='center',fontweight='bold')
x=np.arange(len(names)); w=0.35
a2.bar(x-w/2,[results[m]['cv_mean']*100 for m in names],w,label='CV Acc',color='#3498DB',edgecolor='black')
a2.bar(x+w/2,[a*100 for a in aucs],w,label='AUC×100',color='#E74C3C',edgecolor='black')
a2.set_xticks(x); a2.set_xticklabels(names,rotation=20,ha='right'); a2.legend()
a2.set_title("CV Accuracy vs AUC")
plt.tight_layout(); plt.savefig(os.path.join(CHARTS,"13_model_comparison.png"),dpi=120,bbox_inches='tight'); plt.show()

# ── Chart: Confusion Matrix + ROC ─────────────────────────────
fig,(a1,a2)=plt.subplots(1,2,figsize=(13,5))
fig.suptitle(f"Confusion Matrix & ROC — {best}",fontsize=13,fontweight='bold')
cm=confusion_matrix(y_test,results[best]['yp'])
ConfusionMatrixDisplay(cm,display_labels=['Not Placed','Placed']).plot(ax=a1,colorbar=False,cmap='Blues')
a1.set_title("Confusion Matrix")
fpr,tpr,_=roc_curve(y_test,results[best]['yprob'])
a2.plot(fpr,tpr,color='#E74C3C',linewidth=2,label=f"AUC={results[best]['auc']:.4f}")
a2.plot([0,1],[0,1],'k--'); a2.set_xlabel("FPR"); a2.set_ylabel("TPR"); a2.set_title("ROC Curve"); a2.legend()
plt.tight_layout(); plt.savefig(os.path.join(CHARTS,"14_confusion_roc.png"),dpi=120,bbox_inches='tight'); plt.show()

# ── Feature Importance ─────────────────────────────────────────
rf=results["Random Forest"]["model"]
imp=pd.Series(rf.feature_importances_,index=X.columns).sort_values()
fig,ax=plt.subplots(figsize=(10,7))
imp.plot(kind='barh',ax=ax,color=plt.cm.viridis(np.linspace(0.2,0.9,len(imp))),edgecolor='black')
ax.set_title("Feature Importance — Random Forest",fontsize=13,fontweight='bold')
plt.tight_layout(); plt.savefig(os.path.join(CHARTS,"15_feature_importance.png"),dpi=120,bbox_inches='tight'); plt.show()

print("\n"+"="*55)
print(f"  {'Model':<25}{'Accuracy':>10}{'AUC':>8}")
print(f"  {'-'*43}")
for n,r in results.items():
    star=" ⭐" if n==best else ""
    print(f"  {n:<25}{r['accuracy']*100:>9.2f}%{r['auc']:>8.4f}{star}")
print(f"\n✅ ML PIPELINE COMPLETE — models saved in /models/")
