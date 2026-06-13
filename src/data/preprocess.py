import os
import glob
import json
import numpy as np
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


RAW_DIR = "dataset/raw"
PROCESSED_DIR = "dataset/processed"
MODEL_DIR = "models"

SAMPLE_SIZE = 300_000
RANDOM_STATE = 42


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = [col.strip() for col in df.columns]
    return df


def load_all_csv_files() -> pd.DataFrame:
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
        return df

    benign_df = df[df["BinaryLabel"] == 0]
    attack_df = df[df["BinaryLabel"] == 1]

    half = sample_size // 2

    benign_sample_size = min(len(benign_df), half)
    attack_sample_size = min(len(attack_df), half)

    benign_sample = benign_df.sample(
        n=benign_sample_size,
        random_state=RANDOM_STATE
    )

    attack_sample = attack_df.sample(
        n=attack_sample_size,
        random_state=RANDOM_STATE
    )

    sampled_df = pd.concat([benign_sample, attack_sample], ignore_index=True)

    if len(sampled_df) < sample_size:
        remaining = sample_size - len(sampled_df)
        remaining_df = df.drop(sampled_df.index, errors="ignore")

        if len(remaining_df) > remaining:
            extra_sample = remaining_df.sample(
                n=remaining,
                random_state=RANDOM_STATE
            )
            sampled_df = pd.concat([sampled_df, extra_sample], ignore_index=True)

    sampled_df = sampled_df.sample(frac=1, random_state=RANDOM_STATE).reset_index(drop=True)

    print(f"[INFO] Số dòng sau khi lấy mẫu: {len(sampled_df):,}")
    return sampled_df


def preprocess():
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    os.makedirs(MODEL_DIR, exist_ok=True)

    print("========== BẮT ĐẦU TIỀN XỬ LÝ DỮ LIỆU ==========")

    df = load_all_csv_files()

    if "Label" not in df.columns:
        raise ValueError("Không tìm thấy cột Label. Hãy kiểm tra file CICIDS2017 CSV.")

    print("\n[INFO] Phân bố nhãn ban đầu:")
    print(df["Label"].value_counts())

    # Thay giá trị vô cực bằng NaN rồi xóa dòng lỗi
    df = df.replace([np.inf, -np.inf, "Infinity", "inf", "-inf"], np.nan)
    df = df.dropna()

    # Chuyển nhãn về bài toán nhị phân
    # BENIGN = 0, ATTACK = 1
    df["BinaryLabel"] = df["Label"].apply(
        lambda x: 0 if str(x).strip().upper() == "BENIGN" else 1
    )

    print("\n[INFO] Phân bố BinaryLabel:")
    print(df["BinaryLabel"].value_counts())

    # Lấy mẫu cân bằng để máy không bị quá tải
    df = create_balanced_sample(df, SAMPLE_SIZE)

    # Các cột không đưa vào model
    drop_cols = [
        "Flow ID",
        "Source IP",
        "Source Port",
        "Destination IP",
        "Timestamp",
        "Label",
        "BinaryLabel"
    ]

    feature_cols = [col for col in df.columns if col not in drop_cols]

    X = df[feature_cols]

    # Chỉ giữ cột số
    X = X.select_dtypes(include=[np.number])

    y = df["BinaryLabel"]

    # Lưu danh sách feature dùng cho model
    selected_features = list(X.columns)

    with open(os.path.join(MODEL_DIR, "selected_features.json"), "w", encoding="utf-8") as f:
        json.dump(selected_features, f, indent=4, ensure_ascii=False)

    print(f"\n[INFO] Số feature được chọn: {len(selected_features)}")

    # Chia train/test
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=RANDOM_STATE,
        stratify=y
    )

    # Chuẩn hóa dữ liệu
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Lưu scaler
    joblib.dump(scaler, os.path.join(MODEL_DIR, "scaler.pkl"))

    # Lưu dữ liệu đã xử lý
    np.save(os.path.join(PROCESSED_DIR, "X_train.npy"), X_train_scaled)
    np.save(os.path.join(PROCESSED_DIR, "X_test.npy"), X_test_scaled)
    np.save(os.path.join(PROCESSED_DIR, "y_train.npy"), y_train.to_numpy())
    np.save(os.path.join(PROCESSED_DIR, "y_test.npy"), y_test.to_numpy())

    # Lưu thông tin thống kê
    info = {
        "total_rows_after_cleaning": int(len(df)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "num_features": int(len(selected_features)),
        "features": selected_features,
        "label_mapping": {
            "BENIGN": 0,
            "ATTACK": 1
        }
    }

    with open(os.path.join(PROCESSED_DIR, "preprocess_info.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, indent=4, ensure_ascii=False)

    print("\n========== TIỀN XỬ LÝ HOÀN TẤT ==========")
    print(f"[OK] X_train: {X_train_scaled.shape}")
    print(f"[OK] X_test : {X_test_scaled.shape}")
    print(f"[OK] y_train: {y_train.shape}")
    print(f"[OK] y_test : {y_test.shape}")
    print("[OK] Đã lưu scaler.pkl")
    print("[OK] Đã lưu selected_features.json")
    print("[OK] Đã lưu dữ liệu vào dataset/processed")


if __name__ == "__main__":
    preprocess()