import os
import time
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)


PROCESSED_DIR = "dataset/processed"
MODEL_DIR = "models"
METRICS_DIR = "results/metrics"
CHARTS_DIR = "results/charts"


def ensure_dirs():
    os.makedirs(MODEL_DIR, exist_ok=True)
    os.makedirs(METRICS_DIR, exist_ok=True)
    os.makedirs(CHARTS_DIR, exist_ok=True)


def load_data():
    X_train = np.load(os.path.join(PROCESSED_DIR, "X_train.npy"))
    X_test = np.load(os.path.join(PROCESSED_DIR, "X_test.npy"))
    y_train = np.load(os.path.join(PROCESSED_DIR, "y_train.npy"))
    y_test = np.load(os.path.join(PROCESSED_DIR, "y_test.npy"))

    print("[INFO] Dữ liệu đã load:")
    print(f"X_train: {X_train.shape}")
    print(f"X_test : {X_test.shape}")
    print(f"y_train: {y_train.shape}")
    print(f"y_test : {y_test.shape}")

    return X_train, X_test, y_train, y_test


def evaluate_model(model, X_test, y_test, model_name):
    print(f"\n========== ĐÁNH GIÁ MODEL: {model_name} ==========")

    start_time = time.perf_counter()
    y_pred = model.predict(X_test)
    total_inference_time = time.perf_counter() - start_time

    avg_latency_ms = (total_inference_time / len(X_test)) * 1000

    metrics = {
        "model": model_name,
        "accuracy": accuracy_score(y_test, y_pred),
        "precision": precision_score(y_test, y_pred, zero_division=0),
        "recall": recall_score(y_test, y_pred, zero_division=0),
        "f1_score": f1_score(y_test, y_pred, zero_division=0),
        "total_test_samples": len(X_test),
        "total_inference_time_sec": total_inference_time,
        "avg_inference_latency_ms": avg_latency_ms
    }

    print("\n[METRICS]")
    for key, value in metrics.items():
        print(f"{key}: {value}")

    report = classification_report(
        y_test,
        y_pred,
        target_names=["BENIGN", "ATTACK"],
        zero_division=0
    )

    print("\n[CLASSIFICATION REPORT]")
    print(report)

    # Lưu metrics CSV
    metrics_path = os.path.join(METRICS_DIR, f"{model_name}_metrics.csv")
    pd.DataFrame([metrics]).to_csv(metrics_path, index=False)

    # Lưu classification report TXT
    report_path = os.path.join(METRICS_DIR, f"{model_name}_classification_report.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)

    # Vẽ confusion matrix
    cm = confusion_matrix(y_test, y_pred)
    disp = ConfusionMatrixDisplay(
        confusion_matrix=cm,
        display_labels=["BENIGN", "ATTACK"]
    )

    disp.plot(values_format="d")
    plt.title(f"Confusion Matrix - {model_name}")
    plt.tight_layout()

    chart_path = os.path.join(CHARTS_DIR, f"{model_name}_confusion_matrix.png")
    plt.savefig(chart_path, dpi=300)
    plt.close()

    print(f"\n[OK] Đã lưu metrics: {metrics_path}")
    print(f"[OK] Đã lưu report : {report_path}")
    print(f"[OK] Đã lưu chart  : {chart_path}")


def train_logistic_regression(X_train, X_test, y_train, y_test):
    print("\n========== TRAIN LOGISTIC REGRESSION ==========")

    model = LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        n_jobs=-1
    )

    start_time = time.perf_counter()
    model.fit(X_train, y_train)
    train_time = time.perf_counter() - start_time

    model_path = os.path.join(MODEL_DIR, "lr_model.pkl")
    joblib.dump(model, model_path)

    print(f"[OK] Train Logistic Regression hoàn tất trong {train_time:.2f} giây")
    print(f"[OK] Đã lưu model: {model_path}")

    evaluate_model(model, X_test, y_test, "logistic_regression")


def train_random_forest(X_train, X_test, y_train, y_test):
    print("\n========== TRAIN RANDOM FOREST ==========")

    model = RandomForestClassifier(
        n_estimators=120,
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=1,
        class_weight="balanced",
        n_jobs=-1,
        random_state=42
    )

    start_time = time.perf_counter()
    model.fit(X_train, y_train)
    train_time = time.perf_counter() - start_time

    model_path = os.path.join(MODEL_DIR, "rf_model.pkl")
    joblib.dump(model, model_path)

    print(f"[OK] Train Random Forest hoàn tất trong {train_time:.2f} giây")
    print(f"[OK] Đã lưu model: {model_path}")

    evaluate_model(model, X_test, y_test, "random_forest")


def main():
    ensure_dirs()

    print("========== BẮT ĐẦU HUẤN LUYỆN AI MODEL ==========")

    X_train, X_test, y_train, y_test = load_data()

    train_logistic_regression(X_train, X_test, y_train, y_test)
    train_random_forest(X_train, X_test, y_train, y_test)

    print("\n========== TRAIN MODEL HOÀN TẤT ==========")
    print("[OK] Đã có model AI sẵn sàng cho inference và benchmark")


if __name__ == "__main__":
    main()