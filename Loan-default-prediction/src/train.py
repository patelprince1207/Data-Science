from pathlib import Path
import joblib
import pandas as pd
from sklearn.datasets import fetch_openml
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, f1_score, precision_recall_curve, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
TARGET = "SeriousDlqin2yrs"
FEATURES = ["RevolvingUtilizationOfUnsecuredLines", "age", "NumberOfTime30-59DaysPastDueNotWorse",
            "DebtRatio", "MonthlyIncome", "NumberOfOpenCreditLinesAndLoans", "NumberOfTimes90DaysLate",
            "NumberRealEstateLoansOrLines", "NumberOfTime60-89DaysPastDueNotWorse", "NumberOfDependents"]

def load():
    path = ROOT / "data" / "raw" / "cs-training.csv"
    df = pd.read_csv(path) if path.exists() else fetch_openml(data_id=45577, as_frame=True).frame
    names = {c.lower(): c for c in FEATURES + [TARGET]}
    return df.rename(columns=lambda c: names.get(c.lower(), c))

df = load()
X, y = df[FEATURES].astype(float), df[TARGET].astype(int)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
X_fit, X_val, y_fit, y_val = train_test_split(X_train, y_train, test_size=0.2, stratify=y_train, random_state=42)

models = {
    "LogisticRegression": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                                        LogisticRegression(class_weight="balanced", max_iter=1000)),
    "HistGradientBoosting": HistGradientBoostingClassifier(class_weight="balanced", learning_rate=0.05,
                                                           max_iter=200, max_leaf_nodes=15, random_state=42),
}
scores = {}
for name, m in models.items():
    p = m.fit(X_fit, y_fit).predict_proba(X_val)[:, 1]
    scores[name] = roc_auc_score(y_val, p)
    print(name, "val ROC-AUC", round(scores[name], 4))

best = max(scores, key=scores.get)
model = models[best]
prec, rec, thr = precision_recall_curve(y_val, model.predict_proba(X_val)[:, 1])
f1 = 2 * prec[:-1] * rec[:-1] / (prec[:-1] + rec[:-1] + 1e-12)
threshold = float(thr[f1.argmax()])

p = model.predict_proba(X_test)[:, 1]
pred = p >= threshold
print("best:", best, "threshold:", round(threshold, 3))
for n, v in [("ROC-AUC", roc_auc_score(y_test, p)), ("PR-AUC", average_precision_score(y_test, p)),
             ("Recall", recall_score(y_test, pred)), ("Precision", precision_score(y_test, pred)),
             ("F1", f1_score(y_test, pred))]:
    print(n, round(v, 4))

(ROOT / "models").mkdir(exist_ok=True)
joblib.dump({"model": model, "threshold": threshold, "features": FEATURES}, ROOT / "models" / "model.joblib")
