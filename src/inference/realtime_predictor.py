import os
import json
import joblib
import numpy as np
import pandas as pd


MODEL_DIR = "models"


class RealtimeAIPredictor:
    def __init__(self):
        self.model_path = os.path.join(MODEL_DIR, "realtime_rf_model.pkl")
        self.scaler_path = os.path.join(MODEL_DIR, "realtime_scaler.pkl")
        self.features_path = os.path.join(MODEL_DIR, "realtime_selected_features.json")

        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Không tìm thấy model realtime: {self.model_path}")

        if not os.path.exists(self.scaler_path):
            raise FileNotFoundError(f"Không tìm thấy scaler realtime: {self.scaler_path}")

        if not os.path.exists(self.features_path):
            raise FileNotFoundError(f"Không tìm thấy feature realtime: {self.features_path}")

        self.model = joblib.load(self.model_path)
        self.scaler = joblib.load(self.scaler_path)

        # Tránh nested parallelism khi chạy nhiều AI worker
        if hasattr(self.model, "n_jobs"):
            self.model.n_jobs = 1

        with open(self.features_path, "r", encoding="utf-8") as f:
            self.selected_features = json.load(f)

        print("[OK] Đã load Realtime AI Predictor")
        print(f"[INFO] Model realtime: {self.model_path}")
        print(f"[INFO] Số feature realtime: {len(self.selected_features)}")

    def _prepare_dataframe(self, feature_list):
        df = pd.DataFrame(feature_list)

        for col in self.selected_features:
            if col not in df.columns:
                df[col] = 0

        df = df[self.selected_features]
        df = df.replace([np.inf, -np.inf], 0)
        df = df.fillna(0)

        return df

    def predict_batch(self, feature_list):
        if not feature_list:
            return []

        df = self._prepare_dataframe(feature_list)
        X_scaled = self.scaler.transform(df)

        preds = self.model.predict(X_scaled)

        if hasattr(self.model, "predict_proba"):
            probas = self.model.predict_proba(X_scaled)
            confidences = np.max(probas, axis=1)
        else:
            confidences = np.zeros(len(preds))

        results = []

        for pred, conf in zip(preds, confidences):
            pred = int(pred)

            results.append({
                "prediction": pred,
                "label": "ATTACK" if pred == 1 else "BENIGN",
                "confidence": float(conf)
            })

        return results