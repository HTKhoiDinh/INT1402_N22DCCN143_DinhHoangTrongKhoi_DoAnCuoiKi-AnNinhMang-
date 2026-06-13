import numpy as np

from src.inference.predictor import AIPredictor


def test_predict_one():
    predictor = AIPredictor()

    sample_feature = {
        "Destination Port": 80,
        "Flow Duration": 1000,
        "Total Fwd Packets": 5,
        "Total Backward Packets": 3,
        "Total Length of Fwd Packets": 500,
        "Total Length of Bwd Packets": 300,
        "Fwd Packet Length Max": 200,
        "Fwd Packet Length Min": 40,
        "Fwd Packet Length Mean": 100,
        "Fwd Packet Length Std": 50,
        "Bwd Packet Length Max": 150,
        "Bwd Packet Length Min": 40,
        "Bwd Packet Length Mean": 90,
        "Bwd Packet Length Std": 30,
        "Flow Bytes/s": 800,
        "Flow Packets/s": 8
    }

    result = predictor.predict_one(sample_feature)

    print("\n========== TEST PREDICT ONE ==========")
    print(result)


def test_predict_batch():
    predictor = AIPredictor()

    batch_features = [
        {
            "Destination Port": 80,
            "Flow Duration": 1000,
            "Total Fwd Packets": 5,
            "Total Backward Packets": 3,
            "Total Length of Fwd Packets": 500,
            "Total Length of Bwd Packets": 300,
            "Flow Bytes/s": 800,
            "Flow Packets/s": 8
        },
        {
            "Destination Port": 443,
            "Flow Duration": 500,
            "Total Fwd Packets": 10,
            "Total Backward Packets": 8,
            "Total Length of Fwd Packets": 2000,
            "Total Length of Bwd Packets": 1600,
            "Flow Bytes/s": 3600,
            "Flow Packets/s": 18
        }
    ]

    results = predictor.predict_batch(batch_features)

    print("\n========== TEST PREDICT BATCH ==========")
    for item in results:
        print(item)


def test_predict_scaled_batch():
    predictor = AIPredictor()

    X_test = np.load("dataset/processed/X_test.npy")

    sample = X_test[:10]

    results = predictor.predict_scaled_batch(sample)

    print("\n========== TEST PREDICT SCALED BATCH ==========")
    for item in results:
        print(item)


if __name__ == "__main__":
    test_predict_one()
    test_predict_batch()
    test_predict_scaled_batch()