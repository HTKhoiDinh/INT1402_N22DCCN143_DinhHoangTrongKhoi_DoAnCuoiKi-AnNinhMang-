import os
import json
import joblib
import numpy as np
import pandas as pd


MODEL_DIR = "models"


class AIPredictor:
    def __init__(self, model_name="rf_model.pkl"):
        self.model_path = os.path.join(MODEL_DIR, model_name)
        self.scaler_path = os.path.join(MODEL_DIR, "scaler.pkl")
        self.features_path = os.path.join(MODEL_DIR, "selected_features.json")

        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Không tìm thấy model: {self.model_path}")

        if not os.path.exists(self.scaler_path):
            raise FileNotFoundError(f"Không tìm thấy scaler: {self.scaler_path}")

        if not os.path.exists(self.features_path):
            raise FileNotFoundError(f"Không tìm thấy selected_features: {self.features_path}")

        self.model = joblib.load(self.model_path)
        self.scaler = joblib.load(self.scaler_path)

        with open(self.features_path, "r", encoding="utf-8") as f:
            self.selected_features = json.load(f)

        print("[OK] Đã load AI Predictor")
        print(f"[INFO] Model: {self.model_path}")
        print(f"[INFO] Số feature: {len(self.selected_features)}")

    def _prepare_dataframe(self, feature_list):
        df = pd.DataFrame(feature_list)

        # Nếu thiếu feature nào thì tự thêm giá trị 0
        for col in self.selected_features:
            if col not in df.columns:
                df[col] = 0

        # Chỉ lấy đúng thứ tự feature đã train
        df = df[self.selected_features]

        # Làm sạch dữ liệu
        df = df.replace([np.inf, -np.inf], 0)
        df = df.fillna(0)

        return df

    def predict_one(self, feature_dict):
        df = self._prepare_dataframe([feature_dict])
        X_scaled = self.scaler.transform(df)

        pred = self.model.predict(X_scaled)[0]

        confidence = 0.0
        if hasattr(self.model, "predict_proba"):
            proba = self.model.predict_proba(X_scaled)[0]
            confidence = float(np.max(proba))

        return {
            "prediction": int(pred),
            "label": "ATTACK" if int(pred) == 1 else "BENIGN",
            "confidence": confidence
        }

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
            results.append({
                "prediction": int(pred),
                "label": "ATTACK" if int(pred) == 1 else "BENIGN",
                "confidence": float(conf)
            })

        return results

    def predict_scaled_batch(self, X_scaled):
        """
        Hàm này dùng cho benchmark vì X_test.npy đã được scale sẵn.
        """
        preds = self.model.predict(X_scaled)

        results = []
        for pred in preds:
            results.append({
                "prediction": int(pred),
                "label": "ATTACK" if int(pred) == 1 else "BENIGN"
            })

        return results