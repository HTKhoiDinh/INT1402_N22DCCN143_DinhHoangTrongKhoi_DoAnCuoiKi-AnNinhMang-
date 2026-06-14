import os
import glob
import json
import time
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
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


RAW_DIR = "dataset/raw"
MODEL_DIR = "models"
METRICS_DIR = "results/metrics"
CHARTS_DIR = "results/charts"

RANDOM_STATE = 42
SAMPLE_SIZE = 300_000


REALTIME_FEATURES = [
    "Destination Port",
    "Protocol",
    "Flow Duration",

    "Total Fwd Packets",
    "Total Backward Packets",

    "Total Length of Fwd Packets",
    "Total Length of Bwd Packets",

    "Fwd Packet Length Max",
    "Fwd Packet Length Min",
    "Fwd Packet Length Mean",
    "Fwd Packet Length Std",

    "Bwd Packet Length Max",
    "Bwd Packet Length Min",
    "Bwd Packet Length Mean",
    "Bwd Packet Length Std",

    "Flow Bytes/s",
    "Flow Packets/s",

    "Flow IAT Mean",
    "Flow IAT Std",
    "Flow IAT Max",
    "Flow IAT Min",

    "Fwd IAT Total",
    "Fwd IAT Mean",
    "Fwd IAT Std",
    "Fwd IAT Max",
    "Fwd IAT Min",

    "Bwd IAT Total",
    "Bwd IAT Mean",
    "Bwd IAT Std",
    "Bwd IAT Max",
    "Bwd IAT Min",

    "FIN Flag Count",
    "SYN Flag Count",
    "RST Flag Count",
    "PSH Flag Count",
    "ACK Flag Count",
    "URG Flag Count",

    "Packet Length Min",
    "Packet Length Max",
    "Packet Length Mean",
    "Packet Length Std",
    "Packet Length Variance",

    "Average Packet Size",
    "Avg Fwd Segment Size",
    "Avg Bwd Segment Size",

    "Subflow Fwd Packets",
    "Subflow Fwd Bytes",
    "Subflow Bwd Packets",
    "Subflow Bwd Bytes"
]


def ensure_dirs():
    os.makedirs(MODEL_DIR, exist_ok=True)
    os.makedirs(METRICS_DIR, exist_ok=True)
    os.makedirs(CHARTS_DIR, exist_ok=True)


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = [col.strip() for col in df.columns]
    return df


def load_dataset() -> pd.DataFrame:
    csv_files = glob.glob(os.path.join(RAW_DIR, "*.csv"))

    if not csv_files:
        raise FileNotFoundError("Không tìm thấy file CSV trong dataset/raw")

    dataframes = []

    for file_path in csv_files:
        print(f"[LOAD] {file_path}")
        df = pd.read_csv(file_path, low_memory=False)
        df = clean_column_names(df)
        dataframes.append(df)

    full_df = pd.concat(dataframes, ignore_index=True)
    print(f"[INFO] Tổng số dòng sau khi gộp: {len(full_df):,}")

    return full_df


def create_balanced_sample(df: pd.DataFrame, sample_size: int) -> pd.DataFrame:
    if len(df) <= sample_size:
        return df.sample(frac=1, random_state=RANDOM_STATE).reset_index(drop=True)

    benign_df = df[df["BinaryLabel"] == 0]
    attack_df = df[df["BinaryLabel"] == 1]

    half = sample_size // 2

    benign_n = min(len(benign_df), half)
    attack_n = min(len(attack_df), half)

    benign_sample = benign_df.sample(n=benign_n, random_state=RANDOM_STATE)
    attack_sample = attack_df.sample(n=attack_n, random_state=RANDOM_STATE)

    sampled_df = pd.concat([benign_sample, attack_sample], ignore_index=True)

    remaining = sample_size - len(sampled_df)

    if remaining > 0:
        used_index = set(benign_sample.index).union(set(attack_sample.index))
        remaining_df = df.drop(index=list(used_index), errors="ignore")

        if len(remaining_df) > 0:
            extra_n = min(remaining, len(remaining_df))
            extra_sample = remaining_df.sample(n=extra_n, random_state=RANDOM_STATE)
            sampled_df = pd.concat([sampled_df, extra_sample], ignore_index=True)

    sampled_df = sampled_df.sample(frac=1, random_state=RANDOM_STATE).reset_index(drop=True)

    print(f"[INFO] Số dòng sau khi lấy mẫu: {len(sampled_df):,}")
    print("[INFO] Phân bố BinaryLabel sau lấy mẫu:")
    print(sampled_df["BinaryLabel"].value_counts())

    return sampled_df


def evaluate_model(model, X_test, y_test):
    print("\n========== ĐÁNH GIÁ REALTIME MODEL ==========")

    start_time = time.perf_counter()
    y_pred = model.predict(X_test)
    total_inference_time = time.perf_counter() - start_time

    avg_latency_ms = (total_inference_time / len(X_test)) * 1000

    metrics = {
        "model": "realtime_random_forest",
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

    metrics_path = os.path.join(METRICS_DIR, "realtime_random_forest_metrics.csv")
    pd.DataFrame([metrics]).to_csv(metrics_path, index=False)

    report_path = os.path.join(METRICS_DIR, "realtime_random_forest_classification_report.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)

    cm = confusion_matrix(y_test, y_pred)
    disp = ConfusionMatrixDisplay(
        confusion_matrix=cm,
        display_labels=["BENIGN", "ATTACK"]
    )

    disp.plot(values_format="d")
    plt.title("Confusion Matrix - Realtime Random Forest")
    plt.tight_layout()

    chart_path = os.path.join(CHARTS_DIR, "realtime_random_forest_confusion_matrix.png")
    plt.savefig(chart_path, dpi=300)
    plt.close()

    print(f"\n[OK] Đã lưu metrics: {metrics_path}")
    print(f"[OK] Đã lưu report : {report_path}")
    print(f"[OK] Đã lưu chart  : {chart_path}")


def train_realtime_model():
    ensure_dirs()

    print("========== TRAIN REALTIME FLOW-BASED MODEL ==========")

    df = load_dataset()

    if "Label" not in df.columns:
        raise ValueError("Không tìm thấy cột Label trong dataset")

    print("\n[INFO] Phân bố nhãn ban đầu:")
    print(df["Label"].value_counts())

    df = df.replace([np.inf, -np.inf, "Infinity", "inf", "-inf"], np.nan)
    df = df.dropna()

    df["BinaryLabel"] = df["Label"].apply(
        lambda x: 0 if str(x).strip().upper() == "BENIGN" else 1
    )

    available_features = [feature for feature in REALTIME_FEATURES if feature in df.columns]
    missing_features = [feature for feature in REALTIME_FEATURES if feature not in df.columns]

    print(f"\n[INFO] Số realtime feature mong muốn: {len(REALTIME_FEATURES)}")
    print(f"[INFO] Số feature có trong dataset: {len(available_features)}")

    if missing_features:
        print("\n[WARNING] Một số feature không có trong dataset:")
        for feature in missing_features:
            print(f"- {feature}")

    if len(available_features) < 20:
        raise ValueError("Số feature khả dụng quá ít. Hãy kiểm tra lại tên cột dataset.")

    selected_cols = available_features + ["BinaryLabel"]
    df = df[selected_cols]

    df = create_balanced_sample(df, SAMPLE_SIZE)

    X = df[available_features]
    y = df["BinaryLabel"]

    X = X.replace([np.inf, -np.inf], 0)
    X = X.fillna(0)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=RANDOM_STATE,
        stratify=y
    )

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    print("\n[INFO] Kích thước dữ liệu:")
    print(f"X_train: {X_train_scaled.shape}")
    print(f"X_test : {X_test_scaled.shape}")
    print(f"y_train: {y_train.shape}")
    print(f"y_test : {y_test.shape}")

    model = RandomForestClassifier(
        n_estimators=120,
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=1,
        class_weight="balanced",
        n_jobs=-1,
        random_state=RANDOM_STATE
    )

    print("\n[TRAIN] Random Forest realtime model...")
    start_train = time.perf_counter()
    model.fit(X_train_scaled, y_train)
    train_time = time.perf_counter() - start_train

    print(f"[OK] Train hoàn tất trong {train_time:.2f} giây")

    model_path = os.path.join(MODEL_DIR, "realtime_rf_model.pkl")
    scaler_path = os.path.join(MODEL_DIR, "realtime_scaler.pkl")
    features_path = os.path.join(MODEL_DIR, "realtime_selected_features.json")

    joblib.dump(model, model_path)
    joblib.dump(scaler, scaler_path)

    with open(features_path, "w", encoding="utf-8") as f:
        json.dump(available_features, f, indent=4, ensure_ascii=False)

    print(f"[OK] Đã lưu model : {model_path}")
    print(f"[OK] Đã lưu scaler: {scaler_path}")
    print(f"[OK] Đã lưu feature list: {features_path}")

    evaluate_model(model, X_test_scaled, y_test)

    print("\n========== TRAIN REALTIME MODEL HOÀN TẤT ==========")


if __name__ == "__main__":
    train_realtime_model()