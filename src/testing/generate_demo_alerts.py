import os
import csv
from datetime import datetime


SECURITY_ALERT_LOG = "results/logs/security_alerts.csv"
ENTERPRISE_LOG = "results/logs/enterprise_events.csv"


def ensure_security_alert_log():
    os.makedirs("results/logs", exist_ok=True)

    with open(SECURITY_ALERT_LOG, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "time",
            "severity",
            "src_ip",
            "dst_ip",
            "src_port",
            "dst_port",
            "protocol",
            "total_packets",
            "total_bytes",
            "duration_ms",
            "label",
            "confidence",
            "reason"
        ])


def append_enterprise_event(row):
    file_exists = os.path.exists(ENTERPRISE_LOG)

    with open(ENTERPRISE_LOG, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        if not file_exists:
            writer.writerow([
                "time",
                "src_ip",
                "dst_ip",
                "src_port",
                "dst_port",
                "protocol",
                "total_packets",
                "total_bytes",
                "duration_ms",
                "prediction",
                "label",
                "confidence",
                "severity",
                "latency_ms"
            ])

        writer.writerow(row)


def generate_demo_alerts():
    ensure_security_alert_log()

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    demo_alerts = [
        {
            "severity": "HIGH",
            "src_ip": "192.168.1.58",
            "dst_ip": "192.168.1.1",
            "src_port": 50512,
            "dst_port": 22,
            "protocol": "TCP",
            "total_packets": 38,
            "total_bytes": 4200,
            "duration_ms": 980.5,
            "label": "ATTACK",
            "confidence": 0.97,
            "reason": "Demo alert: suspected SSH brute-force or unauthorized access attempt"
        },
        {
            "severity": "MEDIUM",
            "src_ip": "192.168.1.58",
            "dst_ip": "192.168.1.1",
            "src_port": 50620,
            "dst_port": 445,
            "protocol": "TCP",
            "total_packets": 21,
            "total_bytes": 3150,
            "duration_ms": 740.3,
            "label": "ATTACK",
            "confidence": 0.88,
            "reason": "Demo alert: suspicious SMB probing behavior"
        },
        {
            "severity": "LOW",
            "src_ip": "192.168.1.58",
            "dst_ip": "8.8.8.8",
            "src_port": 53001,
            "dst_port": 53,
            "protocol": "UDP",
            "total_packets": 12,
            "total_bytes": 1560,
            "duration_ms": 310.8,
            "label": "ATTACK",
            "confidence": 0.74,
            "reason": "Demo alert: abnormal DNS query pattern"
        }
    ]

    with open(SECURITY_ALERT_LOG, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        for alert in demo_alerts:
            writer.writerow([
                now,
                alert["severity"],
                alert["src_ip"],
                alert["dst_ip"],
                alert["src_port"],
                alert["dst_port"],
                alert["protocol"],
                alert["total_packets"],
                alert["total_bytes"],
                alert["duration_ms"],
                alert["label"],
                alert["confidence"],
                alert["reason"]
            ])

            append_enterprise_event([
                now,
                alert["src_ip"],
                alert["dst_ip"],
                alert["src_port"],
                alert["dst_port"],
                alert["protocol"],
                alert["total_packets"],
                alert["total_bytes"],
                alert["duration_ms"],
                1,
                alert["label"],
                alert["confidence"],
                alert["severity"],
                25.0
            ])

    print("[OK] Đã tạo demo security alerts")
    print(f"[OK] Security alert log: {SECURITY_ALERT_LOG}")
    print(f"[OK] Enterprise log    : {ENTERPRISE_LOG}")


if __name__ == "__main__":
    generate_demo_alerts()