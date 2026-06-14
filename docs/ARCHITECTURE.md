# Kiến trúc hệ thống

## 1. Tổng quan hệ thống

Đồ án xây dựng hệ thống giám sát mạng doanh nghiệp sử dụng trí tuệ nhân tạo và xử lý đa luồng đáp ứng thời gian thực.

Hệ thống có nhiệm vụ bắt gói tin trực tiếp từ card mạng, gom các packet thành network flow, trích xuất đặc trưng thống kê, đưa dữ liệu vào mô hình AI để phân loại lưu lượng bình thường hoặc bất thường, sau đó ghi log và hiển thị kết quả trên dashboard.

Pipeline tổng quát:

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

---

## 2. Các thành phần chính

### 2.1. Network Interface

Đây là card mạng thật của máy tính, ví dụ Wi-Fi hoặc Ethernet. Hệ thống sử dụng Npcap/Scapy để bắt packet trực tiếp từ interface này.

File liên quan:

```text
src/capture/list_interfaces.py
src/capture/packet_capture.py
```

Lệnh liệt kê interface:

```powershell
python main.py --mode list-interfaces
```

---

### 2.2. Packet Capture Producer

Packet Capture Producer có nhiệm vụ bắt packet từ card mạng và đưa packet vào hàng đợi `packet_queue`.

Thành phần này giúp tách quá trình bắt gói tin khỏi quá trình xử lý phía sau, tránh việc hệ thống bị nghẽn khi lưu lượng mạng tăng nhanh.

File liên quan:

```text
src/pipeline/enterprise_monitor.py
```

---

### 2.3. Packet Queue Buffer

Packet Queue Buffer là hàng đợi trung gian giữa Packet Capture Producer và Flow Builder Consumer.

Vai trò:

```text
Lưu tạm packet vừa capture
Giảm mất packet khi hệ thống xử lý chậm
Tách tốc độ capture và tốc độ xử lý flow
Hỗ trợ kiến trúc producer-consumer
```

Tham số liên quan:

```text
--packet-queue-size
```

---

### 2.4. Flow Builder Consumer

Flow Builder Consumer lấy packet từ `packet_queue`, sau đó gom packet thành network flow.

Mỗi flow được xác định bằng 5-tuple:

```text
Source IP
Destination IP
Source Port
Destination Port
Protocol
```

File liên quan:

```text
src/features/flow_builder.py
```

Các đặc trưng được trích xuất gồm:

```text
Flow Duration
Total Fwd Packets
Total Backward Packets
Total Length of Fwd Packets
Total Length of Bwd Packets
Fwd Packet Length Max/Min/Mean/Std
Bwd Packet Length Max/Min/Mean/Std
Flow Bytes/s
Flow Packets/s
Flow IAT Mean/Std/Max/Min
TCP Flag Counts
Packet Length Statistics
Average Packet Size
Subflow Features
```

Sau khi flow timeout, flow được đưa vào `flow_queue` để AI Worker xử lý.

Tham số liên quan:

```text
--flow-timeout
--min-packets
```

---

### 2.5. Flow Queue Buffer

Flow Queue Buffer là hàng đợi trung gian giữa Flow Builder và AI Worker Pool.

Vai trò:

```text
Lưu tạm flow đã hoàn thành
Hỗ trợ xử lý batch
Giúp AI Worker lấy dữ liệu ổn định
Giảm nghẽn khi số lượng flow tăng cao
```

Tham số liên quan:

```text
--flow-queue-size
--batch-size
```

---

### 2.6. AI Worker Pool

AI Worker Pool gồm nhiều worker chạy song song. Mỗi worker lấy flow từ `flow_queue`, chuẩn hóa dữ liệu bằng scaler, sau đó đưa vào mô hình AI để dự đoán.

File liên quan:

```text
src/inference/realtime_predictor.py
src/pipeline/enterprise_monitor.py
```

Model sử dụng:

```text
models/realtime_rf_model.pkl
models/realtime_scaler.pkl
models/realtime_selected_features.json
```

Kết quả dự đoán gồm:

```text
BENIGN
ATTACK
Confidence score
Inference latency
```

Tham số liên quan:

```text
--workers
--batch-size
```

---

### 2.7. Alert Engine

Alert Engine nhận kết quả từ AI Worker Pool và phân loại mức độ cảnh báo.

Các mức cảnh báo:

```text
NORMAL
LOW
MEDIUM
HIGH
```

Quy tắc xử lý:

```text
BENIGN → NORMAL
ATTACK có confidence cao → HIGH
ATTACK có confidence trung bình → MEDIUM
ATTACK có confidence thấp → LOW
```

Kết quả được ghi vào:

```text
results/logs/enterprise_events.csv
results/logs/security_alerts.csv
```

---

### 2.8. Dashboard

Dashboard được xây dựng bằng Streamlit, dùng để hiển thị trạng thái hệ thống, flow, cảnh báo và kết quả benchmark.

File liên quan:

```text
src/dashboard/app.py
```

Các tab chính:

```text
Enterprise Monitoring
Security Alerts
Performance Benchmark
System Resource
```

Dashboard hiển thị:

```text
Tổng số flow
Số flow BENIGN
Số flow ATTACK
Độ trễ trung bình
P95 latency
Phân bố protocol
Phân bố severity
Top source IP
Top destination port
Security alerts
CPU/RAM usage
Benchmark charts
```

Lệnh chạy:

```powershell
python main.py --mode dashboard
```

---

## 3. Khối huấn luyện mô hình

Trước khi chạy realtime monitoring, hệ thống cần có model AI đã huấn luyện.

Pipeline huấn luyện:

```text
CICIDS2017 CSV Dataset
    ↓
Load dữ liệu
    ↓
Làm sạch dữ liệu
    ↓
Chọn feature phù hợp realtime
    ↓
Chuẩn hóa dữ liệu
    ↓
Train Random Forest
    ↓
Lưu model, scaler, selected features
```

File liên quan:

```text
src/training/train_realtime_model.py
```

Lệnh chạy:

```powershell
python main.py --mode train-realtime
```

Kết quả sinh ra:

```text
models/realtime_rf_model.pkl
models/realtime_scaler.pkl
models/realtime_selected_features.json
results/metrics/realtime_random_forest_metrics.csv
results/charts/realtime_random_forest_confusion_matrix.png
```

---

## 4. Khối benchmark hiệu năng

Hệ thống có module benchmark để đánh giá khả năng xử lý khi sử dụng single-thread, multi-thread và multi-process.

File liên quan:

```text
src/pipeline/benchmark_pipeline.py
src/evaluation/plot_benchmark.py
```

Các chỉ số đánh giá:

```text
Throughput
Average latency
P95 latency
CPU usage
Memory usage
```

Lệnh benchmark:

```powershell
python main.py --mode benchmark --engine thread --workers 4 --batch-size 64 --limit 50000
```

Lệnh vẽ biểu đồ:

```powershell
python main.py --mode plot
```

Kết quả:

```text
results/metrics/benchmark_results.csv
results/charts/*.png
```

---

## 5. Khối demo security alerts

Trong môi trường cá nhân, hệ thống không thực hiện tấn công thật vào hệ thống bên ngoài. Vì vậy, đồ án có module tạo cảnh báo demo để kiểm tra Alert Engine và Dashboard.

File liên quan:

```text
src/testing/generate_demo_alerts.py
```

Lệnh chạy:

```powershell
python main.py --mode demo-alerts
```

Kết quả:

```text
Tạo cảnh báo HIGH
Tạo cảnh báo MEDIUM
Tạo cảnh báo LOW
Ghi vào security_alerts.csv
Hiển thị trên dashboard
```

---

## 6. Luồng chạy chính khi demo

Thứ tự demo đề xuất:

```text
1. Liệt kê card mạng
2. Chạy enterprise monitoring
3. Tạo traffic thật bằng ping hoặc trình duyệt
4. Sinh demo security alerts
5. Mở dashboard
6. Chạy benchmark
7. Vẽ biểu đồ benchmark
```

Các lệnh chính:

```powershell
python main.py --mode list-interfaces
python main.py --mode enterprise --interface "\Device\NPF_{INTERFACE_ID}" --count 3000 --workers 2 --batch-size 16 --flow-timeout 2 --min-packets 1
python main.py --mode demo-alerts
python main.py --mode dashboard
python main.py --mode benchmark --engine thread --workers 4 --batch-size 64 --limit 50000
python main.py --mode plot
```

---

## 7. Vai trò của `main.py`

File `main.py` là điểm vào trung tâm của toàn bộ hệ thống.

Các mode chính:

```text
preprocess
train
train-realtime
benchmark
plot
list-interfaces
capture
live
enterprise
demo-alerts
dashboard
```

Nhờ `main.py`, người dùng không cần nhớ từng đường dẫn file Python bên trong `src/`.

---

## 8. Kết luận kiến trúc

Kiến trúc hệ thống đáp ứng các yêu cầu chính của đề tài:

```text
Giám sát mạng thời gian thực
Bắt packet trực tiếp từ NIC
Gom packet thành flow
Trích xuất feature theo flow
Ứng dụng AI để phát hiện bất thường
Xử lý đa luồng bằng worker pool
Có queue buffer chống nghẽn
Có alert engine
Có dashboard trực quan
Có benchmark hiệu năng
```

Hệ thống có thể mở rộng thêm bằng cách tích hợp database, SIEM, email alert, Telegram alert, Docker hoặc GPU inference trong các phiên bản tiếp theo.
