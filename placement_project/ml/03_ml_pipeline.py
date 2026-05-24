"""
============================================================
FILE: 03_ml_pipeline.py
PROJECT: Placement Data Analysis & Prediction System
DESCRIPTION: Complete ML Pipeline — Train, Evaluate, Save
MODELS: Logistic Regression, Decision Tree, Random Forest, XGBoost
============================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import os
import warnings
warnings.filterwarnings('ignore')

from sklearn.model_selection    import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing      import LabelEncoder, StandardScaler
from sklearn.linear_model       import LogisticRegression
from sklearn.tree               import DecisionTreeClassifier
from sklearn.ensemble           import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics            import (accuracy_score, classification_report,
                                         confusion_matrix, roc_auc_score,
                                         roc_curve, ConfusionMatrixDisplay)
from sklearn.inspection         import permutation_importance

try:
    from xgboost import XGBClassifier
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False
    print("⚠️  XGBoost not installed — skipping. Run: pip install xgboost")

# ─────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────
DATA_PATH   = "../data/placement_cleaned.csv"
MODEL_DIR   = "../models"
CHARTS_DIR  = "../charts"
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(CHARTS_DIR, exist_ok=True)

print("=" * 60)
print("  MACHINE LEARNING PIPELINE")
print("=" * 60)

# ─────────────────────────────────────────
# STEP 1: Load Data
# ─────────────────────────────────────────
try:
    df = pd.read_csv(DATA_PATH)
except FileNotFoundError:
    print("⚠️  Run 01_data_cleaning.py first!")
    raise

print(f"\n✅ Data loaded: {df.shape}")
print(f"   Placement rate: {df['placed'].mean()*100:.1f}%")


# ─────────────────────────────────────────
# STEP 2: Feature Selection
# ─────────────────────────────────────────
FEATURE_COLS = [
    'gender', 'age', 'degree', 'branch',
    'cgpa', 'backlogs', 'internships', 'certifications',
    'coding_skills', 'communication_skills', 'aptitude_score',
    'projects', 'skill_score', 'readiness_score'
]
TARGET = 'placed'

df_ml = df[FEATURE_COLS + [TARGET]].copy()
print(f"\n  Features used: {FEATURE_COLS}")


# ─────────────────────────────────────────
# STEP 3: Label Encoding
# ─────────────────────────────────────────
le_dict = {}
cat_cols = ['gender', 'degree', 'branch']

for col in cat_cols:
    le = LabelEncoder()
    df_ml[col] = le.fit_transform(df_ml[col].astype(str))
    le_dict[col] = le

# Save encoders
joblib.dump(le_dict, f"{MODEL_DIR}/label_encoders.pkl")
print("\n✅ Label encoding done")
print(f"   Gender classes  : {le_dict['gender'].classes_}")
print(f"   Degree classes  : {le_dict['degree'].classes_}")
print(f"   Branch classes  : {le_dict['branch'].classes_}")


# ─────────────────────────────────────────
# STEP 4: Train-Test Split
# ─────────────────────────────────────────
X = df_ml.drop(TARGET, axis=1)
y = df_ml[TARGET]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

print(f"\n✅ Train-Test Split:")
print(f"   Train: {X_train.shape[0]} samples | Test: {X_test.shape[0]} samples")
print(f"   Train placement: {y_train.mean()*100:.1f}%")
print(f"   Test  placement: {y_test.mean()*100:.1f}%")


# ─────────────────────────────────────────
# STEP 5: Feature Scaling
# ─────────────────────────────────────────
scaler = StandardScaler()
X_train_sc = scaler.fit_transform(X_train)
X_test_sc  = scaler.transform(X_test)
joblib.dump(scaler, f"{MODEL_DIR}/scaler.pkl")
print("\n✅ Feature scaling done")


# ─────────────────────────────────────────
# STEP 6: Model Definitions
# ─────────────────────────────────────────
models = {
    "Logistic Regression": LogisticRegression(
        max_iter=1000, random_state=42, C=1.0),
    "Decision Tree": DecisionTreeClassifier(
        max_depth=6, min_samples_split=10, random_state=42),
    "Random Forest": RandomForestClassifier(
        n_estimators=200, max_depth=10, min_samples_split=5,
        random_state=42, n_jobs=-1),
    "Gradient Boosting": GradientBoostingClassifier(
        n_estimators=200, learning_rate=0.1, max_depth=4, random_state=42),
}
if HAS_XGBOOST:
    models["XGBoost"] = XGBClassifier(
        n_estimators=200, learning_rate=0.1, max_depth=4,
        use_label_encoder=False, eval_metric='logloss', random_state=42)


# ─────────────────────────────────────────
# STEP 7: Train & Evaluate All Models
# ─────────────────────────────────────────
print("\n" + "─" * 60)
print("STEP 7: MODEL TRAINING & EVALUATION")
print("─" * 60)

results = {}
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

for name, model in models.items():
    print(f"\n  Training {name}...")
    # Use scaled data for Logistic Regression, raw for tree-based
    X_tr = X_train_sc if "Logistic" in name else X_train
    X_te = X_test_sc  if "Logistic" in name else X_test

    model.fit(X_tr, y_train)
    y_pred = model.predict(X_te)
    y_prob = model.predict_proba(X_te)[:, 1]

    acc   = accuracy_score(y_test, y_pred)
    auc   = roc_auc_score(y_test, y_prob)
    cv_sc = cross_val_score(model, X_tr, y_train, cv=cv,
                            scoring='accuracy', n_jobs=-1)

    results[name] = {
        "model":     model,
        "accuracy":  acc,
        "auc":       auc,
        "cv_mean":   cv_sc.mean(),
        "cv_std":    cv_sc.std(),
        "y_pred":    y_pred,
        "y_prob":    y_prob,
    }

    print(f"    Accuracy : {acc*100:.2f}%")
    print(f"    ROC-AUC  : {auc:.4f}")
    print(f"    CV Score : {cv_sc.mean()*100:.2f}% ± {cv_sc.std()*100:.2f}%")
    print(f"\n    Classification Report:")
    print(classification_report(y_test, y_pred,
                                target_names=['Not Placed', 'Placed']))


# ─────────────────────────────────────────
# STEP 8: Save Best Model (Random Forest)
# ─────────────────────────────────────────
best_model_name = max(results, key=lambda k: results[k]['accuracy'])
best_model      = results[best_model_name]["model"]

joblib.dump(best_model, f"{MODEL_DIR}/best_model.pkl")
joblib.dump(list(X.columns), f"{MODEL_DIR}/feature_names.pkl")
print(f"\n✅ Best Model: {best_model_name}")
print(f"   Accuracy : {results[best_model_name]['accuracy']*100:.2f}%")
print(f"   Saved to : {MODEL_DIR}/best_model.pkl")


# ─────────────────────────────────────────
# CHART 13: Model Accuracy Comparison
# ─────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle("Chart 13 — Model Performance Comparison", fontsize=15, fontweight='bold')

model_names = list(results.keys())
accuracies  = [results[m]['accuracy'] * 100 for m in model_names]
auc_scores  = [results[m]['auc'] for m in model_names]
cv_means    = [results[m]['cv_mean'] * 100 for m in model_names]

colors = ['#3498DB', '#E67E22', '#2ECC71', '#9B59B6', '#E74C3C'][:len(model_names)]

bars = axes[0].bar(model_names, accuracies, color=colors, edgecolor='black', width=0.6)
axes[0].set_title("Test Accuracy (%)")
axes[0].set_ylabel("Accuracy (%)")
axes[0].set_ylim(50, 100)
axes[0].set_xticklabels(model_names, rotation=20, ha='right')
for bar, val in zip(bars, accuracies):
    axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                 f"{val:.1f}%", ha='center', fontweight='bold')

x = np.arange(len(model_names))
w = 0.35
axes[1].bar(x - w/2, cv_means,    w, label='CV Accuracy', color='#3498DB', edgecolor='black')
axes[1].bar(x + w/2, [a*100 for a in auc_scores], w,
            label='AUC × 100', color='#E74C3C', edgecolor='black')
axes[1].set_title("CV Accuracy vs ROC-AUC")
axes[1].set_xticks(x)
axes[1].set_xticklabels(model_names, rotation=20, ha='right')
axes[1].legend()

plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/13_model_comparison.png", dpi=150, bbox_inches='tight')
plt.show()
print("✅ Chart 13 saved")


# ─────────────────────────────────────────
# CHART 14: Confusion Matrix (Best Model)
# ─────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle(f"Chart 14 — Confusion Matrix & ROC Curve ({best_model_name})",
             fontsize=14, fontweight='bold')

cm = confusion_matrix(y_test, results[best_model_name]['y_pred'])
disp = ConfusionMatrixDisplay(confusion_matrix=cm,
                               display_labels=['Not Placed', 'Placed'])
disp.plot(ax=axes[0], colorbar=False, cmap='Blues')
axes[0].set_title("Confusion Matrix")

fpr, tpr, _ = roc_curve(y_test, results[best_model_name]['y_prob'])
axes[1].plot(fpr, tpr, color='#E74C3C', linewidth=2,
             label=f"AUC = {results[best_model_name]['auc']:.4f}")
axes[1].plot([0, 1], [0, 1], 'k--', linewidth=1)
axes[1].set_xlabel("False Positive Rate")
axes[1].set_ylabel("True Positive Rate")
axes[1].set_title("ROC Curve")
axes[1].legend()

plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/14_confusion_roc.png", dpi=150, bbox_inches='tight')
plt.show()
print("✅ Chart 14 saved")


# ─────────────────────────────────────────
# CHART 15: Feature Importance
# ─────────────────────────────────────────
rf_model   = results["Random Forest"]["model"]
importances = pd.Series(rf_model.feature_importances_, index=X.columns)
importances = importances.sort_values(ascending=True)

fig, ax = plt.subplots(figsize=(10, 8))
colors_fi = plt.cm.viridis(np.linspace(0.2, 0.9, len(importances)))
importances.plot(kind='barh', ax=ax, color=colors_fi, edgecolor='black')
ax.set_title("Chart 15 — Random Forest Feature Importance", fontsize=14, fontweight='bold')
ax.set_xlabel("Importance Score")
for bar, val in zip(ax.patches, importances):
    ax.text(val + 0.002, bar.get_y() + bar.get_height()/2,
            f"{val:.3f}", va='center', fontsize=9)
plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/15_feature_importance.png", dpi=150, bbox_inches='tight')
plt.show()
print("✅ Chart 15 saved")


# ─────────────────────────────────────────
# STEP 9: Prediction Example
# ─────────────────────────────────────────
print("\n" + "─" * 60)
print("STEP 9: STUDENT PREDICTION EXAMPLE")
print("─" * 60)

# Example student profile
example_student = {
    'gender':               'Male',
    'age':                  21,
    'degree':               'B.Tech',
    'branch':               'CSE',
    'cgpa':                 8.2,
    'backlogs':             0,
    'internships':          2,
    'certifications':       3,
    'coding_skills':        8,
    'communication_skills': 7,
    'aptitude_score':       82,
    'projects':             3,
    'skill_score':          round(8*0.4 + 7*0.3 + 82/10*0.3, 2),
    'readiness_score':      round(8.2*4 + 2*5 + 3*2 + (8*0.4+7*0.3+82/10*0.3)*3 - 0*5, 1)
}

sample_df = pd.DataFrame([example_student])

# Encode categoricals
for col in cat_cols:
    sample_df[col] = le_dict[col].transform(sample_df[col].astype(str))

pred_class = best_model.predict(sample_df)[0]
pred_prob  = best_model.predict_proba(sample_df)[0][1]

print(f"\n  Student Profile:")
for k, v in example_student.items():
    if k not in ['skill_score', 'readiness_score']:
        print(f"    {k:<25}: {v}")
print(f"\n  🎯 Prediction   : {'✅ PLACED' if pred_class == 1 else '❌ NOT PLACED'}")
print(f"  📊 Probability  : {pred_prob*100:.1f}%")
risk_level = "Low Risk" if pred_prob > 0.75 else "Medium Risk" if pred_prob > 0.5 else "High Risk"
print(f"  ⚠️  Risk Level   : {risk_level}")


# ─────────────────────────────────────────
# Summary
# ─────────────────────────────────────────
print("\n" + "=" * 60)
print("  ML PIPELINE SUMMARY")
print("=" * 60)
print(f"\n  {'Model':<25} {'Accuracy':>10} {'AUC':>8} {'CV Mean':>10}")
print(f"  {'─'*25} {'─'*10} {'─'*8} {'─'*10}")
for name, r in results.items():
    marker = " ⭐" if name == best_model_name else ""
    print(f"  {name:<25} {r['accuracy']*100:>9.2f}% {r['auc']:>8.4f} {r['cv_mean']*100:>9.2f}%{marker}")

print(f"\n  Best Model: {best_model_name}")
print(f"  Why Random Forest? Handles non-linear relationships,")
print(f"  resistant to overfitting, provides feature importance,")
print(f"  works well with mixed data types.")
print("\n✅ ML PIPELINE COMPLETE")
