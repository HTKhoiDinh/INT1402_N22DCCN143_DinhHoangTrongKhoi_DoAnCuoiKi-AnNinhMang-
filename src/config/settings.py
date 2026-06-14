"""
Cấu hình trung tâm cho hệ thống Enterprise AI-Based Real-Time Network Monitoring.

File này gom các đường dẫn, tham số mặc định, tên file model,
tên file log và các mức cảnh báo vào một nơi để dễ quản lý.
"""

from pathlib import Path


# =========================
# PROJECT ROOT
# =========================

BASE_DIR = Path(__file__).resolve().parents[2]


# =========================
# DATASET PATHS
# =========================

DATASET_DIR = BASE_DIR / "dataset"
RAW_DATA_DIR = DATASET_DIR / "raw"
PROCESSED_DATA_DIR = DATASET_DIR / "processed"
SAMPLE_DATA_DIR = DATASET_DIR / "sample"


# =========================
# MODEL PATHS
# =========================

MODEL_DIR = BASE_DIR / "models"

BASELINE_LR_MODEL = MODEL_DIR / "lr_model.pkl"
BASELINE_RF_MODEL = MODEL_DIR / "rf_model.pkl"
BASELINE_SCALER = MODEL_DIR / "scaler.pkl"
BASELINE_FEATURES = MODEL_DIR / "selected_features.json"

REALTIME_RF_MODEL = MODEL_DIR / "realtime_rf_model.pkl"
REALTIME_SCALER = MODEL_DIR / "realtime_scaler.pkl"
REALTIME_FEATURES = MODEL_DIR / "realtime_selected_features.json"


# =========================
# RESULT PATHS
# =========================

RESULTS_DIR = BASE_DIR / "results"
CHARTS_DIR = RESULTS_DIR / "charts"
METRICS_DIR = RESULTS_DIR / "metrics"
LOGS_DIR = RESULTS_DIR / "logs"
REPORTS_DIR = RESULTS_DIR / "reports"


# =========================
# LOG FILES
# =========================

LIVE_PACKET_LOG = LOGS_DIR / "live_predictions.csv"
ENTERPRISE_LOG = LOGS_DIR / "enterprise_events.csv"
SECURITY_ALERT_LOG = LOGS_DIR / "security_alerts.csv"


# =========================
# METRIC FILES
# =========================

BENCHMARK_RESULTS = METRICS_DIR / "benchmark_results.csv"

REALTIME_METRICS = METRICS_DIR / "realtime_random_forest_metrics.csv"
REALTIME_CLASSIFICATION_REPORT = METRICS_DIR / "realtime_random_forest_classification_report.txt"
REALTIME_CONFUSION_MATRIX = CHARTS_DIR / "realtime_random_forest_confusion_matrix.png"


# =========================
# DEFAULT RUNTIME PARAMETERS
# =========================

DEFAULT_WORKERS = 2
DEFAULT_BATCH_SIZE = 16
DEFAULT_PACKET_QUEUE_SIZE = 10000
DEFAULT_FLOW_QUEUE_SIZE = 5000
DEFAULT_FLOW_TIMEOUT = 2.0
DEFAULT_MIN_PACKETS = 1


# =========================
# LABELS
# =========================

LABEL_BENIGN = "BENIGN"
LABEL_ATTACK = "ATTACK"

LABEL_MAPPING = {
    LABEL_BENIGN: 0,
    LABEL_ATTACK: 1
}


# =========================
# ALERT SEVERITY
# =========================

SEVERITY_NORMAL = "NORMAL"
SEVERITY_LOW = "LOW"
SEVERITY_MEDIUM = "MEDIUM"
SEVERITY_HIGH = "HIGH"

ALERT_LEVELS = [
    SEVERITY_NORMAL,
    SEVERITY_LOW,
    SEVERITY_MEDIUM,
    SEVERITY_HIGH
]


# =========================
# ATTACK CONFIDENCE THRESHOLDS
# =========================

HIGH_ALERT_THRESHOLD = 0.95
MEDIUM_ALERT_THRESHOLD = 0.80
LOW_ALERT_THRESHOLD = 0.50


# =========================
# DASHBOARD
# =========================

DASHBOARD_TITLE = "Enterprise AI-Based Real-Time Network Monitoring System"
DASHBOARD_LAYOUT = "wide"