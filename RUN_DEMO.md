# Hướng dẫn chạy demo hệ thống

## 1. Kích hoạt môi trường ảo

Mở terminal tại thư mục project:

```powershell
cd C:\PC\AI_Network_Monitoring
```

Kích hoạt môi trường ảo:

```powershell
.\venv\Scripts\activate
```

Nếu terminal hiện `(venv)` là thành công.

---

## 2. Kiểm tra các thư viện

```powershell
python --version
pip list
```

Nếu thiếu thư viện, cài lại bằng:

```powershell
pip install -r requirements.txt
```

---

## 3. Liệt kê card mạng

```powershell
python main.py --mode list-interfaces
```

Chọn interface đang dùng mạng. Ví dụ:

```text
\Device\NPF_{0D8A7291-665B-446A-AB11-32758D67C19E}
```

---

## 4. Chạy Enterprise Flow-Based Monitoring

Lệnh mẫu:

```powershell
python main.py --mode enterprise --interface "\Device\NPF_{0D8A7291-665B-446A-AB11-32758D67C19E}" --count 3000 --workers 2 --batch-size 16 --flow-timeout 2 --min-packets 1
```

Trong lúc hệ thống đang chạy, tạo lưu lượng mạng bình thường bằng cách mở trình duyệt hoặc chạy:

```powershell
ping 8.8.8.8 -n 30
```

Kết quả sẽ được ghi vào:

```text
results/logs/enterprise_events.csv
results/logs/security_alerts.csv
```

---

## 5. Tạo demo cảnh báo bảo mật

Để kiểm tra tab Security Alerts trên dashboard, chạy:

```powershell
python main.py --mode demo-alerts
```

Lệnh này tạo cảnh báo mẫu gồm:

```text
HIGH
MEDIUM
LOW
```

Lưu ý: đây là cảnh báo demo an toàn, không thực hiện tấn công thật vào hệ thống bên ngoài.

---

## 6. Mở dashboard

```powershell
python main.py --mode dashboard
```

Dashboard gồm các tab:

```text
Enterprise Monitoring
Security Alerts
Performance Benchmark
System Resource
```

---

## 7. Chạy benchmark hiệu năng

### 7.1. Single-thread

```powershell
python main.py --mode benchmark --engine single --batch-size 32 --limit 50000
```

### 7.2. Multi-thread

```powershell
python main.py --mode benchmark --engine thread --workers 4 --batch-size 64 --limit 50000
```

### 7.3. Multi-process

```powershell
python main.py --mode benchmark --engine process --workers 4 --batch-size 32 --limit 50000
```

Kết quả benchmark được lưu tại:

```text
results/metrics/benchmark_results.csv
```

---

## 8. Vẽ biểu đồ benchmark

```powershell
python main.py --mode plot
```

Biểu đồ được lưu tại:

```text
results/charts/
```

Một số biểu đồ chính:

```text
throughput_comparison.png
avg_latency_comparison.png
p95_latency_comparison.png
batch_size_vs_throughput.png
worker_scalability.png
```

---

## 9. Huấn luyện lại model realtime

Chạy lệnh:

```powershell
python main.py --mode train-realtime
```

Sau khi chạy xong, hệ thống tạo các file:

```text
models/realtime_rf_model.pkl
models/realtime_scaler.pkl
models/realtime_selected_features.json
results/metrics/realtime_random_forest_metrics.csv
results/charts/realtime_random_forest_confusion_matrix.png
```

---

## 10. Thứ tự demo khuyến nghị khi thuyết trình

```text
1. python main.py --mode list-interfaces
2. python main.py --mode enterprise --interface "\Device\NPF_{INTERFACE_ID}" --count 3000 --workers 2 --batch-size 16 --flow-timeout 2 --min-packets 1
3. python main.py --mode demo-alerts
4. python main.py --mode dashboard
5. python main.py --mode benchmark --engine thread --workers 4 --batch-size 64 --limit 50000
6. python main.py --mode plot
```

---

## 11. Mô tả ngắn pipeline demo

```text
Network Interface
    ↓
Packet Capture Producer
    ↓
Packet Queue Buffer
    ↓
Flow Builder Consumer
    ↓
Flow Queue Buffer
    ↓
AI Worker Pool
    ↓
Alert Engine
    ↓
Enterprise Logs + Security Alerts
    ↓
Dashboard
```

Hệ thống bắt packet trực tiếp từ card mạng, gom packet thành flow, trích xuất đặc trưng thống kê, đưa vào mô hình AI để phân loại BENIGN hoặc ATTACK, sau đó ghi log và hiển thị kết quả trên dashboard.
