import os
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

os.makedirs("model", exist_ok=True)

clean_path = os.path.join("data", "pps_kendari_clean.csv")
if not os.path.exists(clean_path):
    clean_path = os.path.join("Data", "pps_kendari_clean.csv")

df = pd.read_csv(clean_path)

feature_names = [
    "Produksi_Kg",
    "Harga_Rp_Kg",
    "Nilai_Produksi_Rp",
    "Log_Produksi",
    "Rasio_Harga_Terhadap_Median",
    "Kode_Kondisi_PPS"
]

class_labels = {
    0: "Kelas 0: Komoditas Skala Lokal",
    1: "Kelas 1: Komoditas Unggulan Menengah",
    2: "Kelas 2: Komoditas Utama Industri/Ekspor"
}

X = df[feature_names]
y = df["Kelas_Komoditas"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

models = {
    "Extra Trees (Model Utama)": ExtraTreesClassifier(n_estimators=200, random_state=42),
    "Random Forest": RandomForestClassifier(n_estimators=200, random_state=42),
    "MLP Neural Network": Pipeline([
        ("scaler", StandardScaler()),
        ("mlp", MLPClassifier(hidden_layer_sizes=(64, 32), max_iter=1000, random_state=42))
    ])
}

metrics_summary = []
conf_matrices = {}

for name, clf in models.items():
    cv_scores = cross_val_score(clf, X_train, y_train, cv=cv, scoring="accuracy")
    clf.fit(X_train, y_train)
    y_pred = clf.predict(X_test)

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, average="macro", zero_division=0)
    rec = recall_score(y_test, y_pred, average="macro", zero_division=0)
    f1 = f1_score(y_test, y_pred, average="macro", zero_division=0)
    cm = confusion_matrix(y_test, y_pred).tolist()

    metrics_summary.append({
        "Algoritma": name,
        "CV_Mean": round(float(cv_scores.mean()), 4),
        "CV_Std": round(float(cv_scores.std()), 4),
        "Test_Accuracy": round(float(acc), 4),
        "Precision": round(float(prec), 4),
        "Recall": round(float(rec), 4),
        "F1_Score": round(float(f1), 4)
    })
    conf_matrices[name] = cm

bundle = {
    "models": models,
    "feature_names": feature_names,
    "class_labels": class_labels,
    "metrics_summary": metrics_summary,
    "confusion_matrices": conf_matrices
}

out_model = os.path.join("model", "hasil_laut_kendari_bundle.joblib")
joblib.dump(bundle, out_model)

print("[SUKSES] Pelatihan Extra Trees & Model Pembanding Selesai!")
print(pd.DataFrame(metrics_summary).to_string(index=False))