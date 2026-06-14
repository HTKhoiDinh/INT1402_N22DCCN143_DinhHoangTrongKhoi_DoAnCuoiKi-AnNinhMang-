# Kế hoạch thực nghiệm và đánh giá kết quả

## 1. Mục tiêu thực nghiệm

Mục tiêu của phần thực nghiệm là đánh giá hệ thống giám sát mạng doanh nghiệp sử dụng AI theo các khía cạnh:

```text
Độ chính xác của mô hình AI
Khả năng xử lý thời gian thực
Hiệu năng khi dùng single-thread, multi-thread và multi-process
Ảnh hưởng của batch size đến throughput và latency
Khả năng mở rộng khi tăng số worker
Khả năng hiển thị log và cảnh báo trên dashboard
```

---

## 2. Môi trường thực nghiệm

Hệ thống được triển khai trên máy cá nhân sử dụng Python và các thư viện xử lý dữ liệu, học máy, bắt gói tin và dashboard.

Các thành phần chính:

```text
Python 3.12
Scapy/Npcap
Pandas
NumPy
Scikit-learn
Joblib
Streamlit
Plotly
Matplotlib
Psutil
```

Dataset sử dụng:

```text
CICIDS2017 - MachineLearningCSV
```

Các file dữ liệu được đặt tại:

```text
dataset/raw/
```

---

## 3. Thực nghiệm 1 — Tiền xử lý dữ liệu

### 3.1. Mục tiêu

Chuyển đổi dữ liệu CICIDS2017 thành dạng phù hợp để huấn luyện mô hình AI.

### 3.2. Các bước xử lý

```text
Đọc toàn bộ file CSV trong dataset/raw/
Chuẩn hóa tên cột
Loại bỏ dữ liệu lỗi, NaN, Infinity
Chuyển nhãn BENIGN thành 0
Chuyển các nhãn tấn công thành 1
Cân bằng số lượng mẫu BENIGN và ATTACK
Chia tập train/test
Chuẩn hóa feature bằng scaler
Lưu dữ liệu đã xử lý
```

### 3.3. File liên quan

```text
src/data/preprocess.py
```

### 3.4. Lệnh chạy

```powershell
python main.py --mode preprocess
```

### 3.5. Kết quả đầu ra

```text
dataset/processed/X_train.npy
dataset/processed/X_test.npy
dataset/processed/y_train.npy
dataset/processed/y_test.npy
dataset/processed/preprocess_info.json
models/scaler.pkl
models/selected_features.json
```

---

## 4. Thực nghiệm 2 — Huấn luyện mô hình AI cơ bản

### 4.1. Mục tiêu

Huấn luyện và so sánh mô hình Logistic Regression và Random Forest trên dữ liệu đã xử lý.

### 4.2. File liên quan

```text
src/training/train_model.py
```

### 4.3. Lệnh chạy

```powershell
python main.py --mode train
```

### 4.4. Kết quả đầu ra

```text
models/lr_model.pkl
models/rf_model.pkl
results/metrics/logistic_regression_metrics.csv
results/metrics/random_forest_metrics.csv
results/charts/logistic_regression_confusion_matrix.png
results/charts/random_forest_confusion_matrix.png
```

### 4.5. Chỉ số đánh giá

```text
Accuracy
Precision
Recall
F1-score
Confusion Matrix
```

---

## 5. Thực nghiệm 3 — Huấn luyện mô hình realtime flow-based

### 5.1. Mục tiêu

Huấn luyện mô hình phù hợp với hệ thống giám sát realtime dựa trên flow.

Mô hình này sử dụng các feature có thể trích xuất được từ packet/flow trong thời gian thực.

### 5.2. File liên quan

```text
src/training/train_realtime_model.py
```

### 5.3. Lệnh chạy

```powershell
python main.py --mode train-realtime
```

### 5.4. Kết quả đầu ra

```text
models/realtime_rf_model.pkl
models/realtime_scaler.pkl
models/realtime_selected_features.json
results/metrics/realtime_random_forest_metrics.csv
results/metrics/realtime_random_forest_classification_report.txt
results/charts/realtime_random_forest_confusion_matrix.png
```

### 5.5. Chỉ số đánh giá

```text
Accuracy
Precision
Recall
F1-score
Average inference latency
Confusion Matrix
```

### 5.6. Vai trò trong hệ thống

Mô hình realtime là mô hình chính được sử dụng trong pipeline Enterprise Monitoring:

```text
Packet Capture
→ Flow Builder
→ Realtime AI Model
→ Alert Engine
→ Dashboard
```

---

## 6. Thực nghiệm 4 — Kiểm tra Flow Builder

### 6.1. Mục tiêu

Kiểm tra khả năng gom packet thành network flow dựa trên 5-tuple:

```text
Source IP
Destination IP
Source Port
Destination Port
Protocol
```

### 6.2. File liên quan

```text
src/features/flow_builder.py
src/features/test_flow_builder.py
```

### 6.3. Lệnh chạy

```powershell
python -m src.features.test_flow_builder --interface "\Device\NPF_{INTERFACE_ID}" --count 300 --timeout 2
```

### 6.4. Kết quả cần quan sát

```text
Hệ thống bắt được packet thật
Packet được gom thành flow
Có thông tin source IP, destination IP, port, protocol
Có thống kê số packet, số byte và duration
```

---

## 7. Thực nghiệm 5 — Chạy Enterprise Realtime Monitoring

### 7.1. Mục tiêu

Kiểm tra toàn bộ pipeline realtime:

```text
Packet Capture Producer
→ Packet Queue Buffer
→ Flow Builder Consumer
→ Flow Queue Buffer
→ AI Worker Pool
→ Alert Engine
→ Enterprise Logs
```

### 7.2. File liên quan

```text
src/pipeline/enterprise_monitor.py
src/features/flow_builder.py
src/inference/realtime_predictor.py
```

### 7.3. Lệnh chạy

```powershell
python main.py --mode enterprise --interface "\Device\NPF_{INTERFACE_ID}" --count 3000 --workers 2 --batch-size 16 --flow-timeout 2 --min-packets 1
```

### 7.4. Tạo traffic trong lúc chạy

```powershell
ping 8.8.8.8 -n 30
```

Hoặc mở trình duyệt truy cập một vài website.

### 7.5. Kết quả đầu ra

```text
results/logs/enterprise_events.csv
results/logs/security_alerts.csv
```

### 7.6. Chỉ số quan sát

```text
Tổng số packet capture
Tổng số flow xử lý
Số flow BENIGN
Số flow ATTACK
Số cảnh báo
Throughput
Average prediction latency
```

---

## 8. Thực nghiệm 6 — Tạo cảnh báo demo

### 8.1. Mục tiêu

Tạo dữ liệu cảnh báo an toàn để kiểm tra Alert Engine và Dashboard trong môi trường cá nhân.

### 8.2. File liên quan

```text
src/testing/generate_demo_alerts.py
```

### 8.3. Lệnh chạy

```powershell
python main.py --mode demo-alerts
```

### 8.4. Kết quả đầu ra

```text
Security alert HIGH
Security alert MEDIUM
Security alert LOW
Ghi vào results/logs/security_alerts.csv
Hiển thị trong tab Security Alerts
```

### 8.5. Ghi chú

Cảnh báo demo không phải là tấn công thật. Chức năng này dùng để kiểm tra dashboard và cơ chế phân loại mức độ cảnh báo trong môi trường an toàn.

---

## 9. Thực nghiệm 7 — Dashboard

### 9.1. Mục tiêu

Kiểm tra khả năng hiển thị trực quan dữ liệu giám sát, cảnh báo và benchmark.

### 9.2. File liên quan

```text
src/dashboard/app.py
```

### 9.3. Lệnh chạy

```powershell
python main.py --mode dashboard
```

### 9.4. Các tab dashboard

```text
Enterprise Monitoring
Security Alerts
Performance Benchmark
System Resource
```

### 9.5. Nội dung cần kiểm tra

```text
Tổng số flow
Số BENIGN flow
Số ATTACK flow
Số cảnh báo HIGH/MEDIUM/LOW
Protocol distribution
Severity distribution
Top source IP
Top destination port
Latency chart
Benchmark table
CPU/RAM usage
```

---

## 10. Thực nghiệm 8 — Benchmark single-thread, multi-thread, multi-process

### 10.1. Mục tiêu

Đánh giá hiệu năng inference khi sử dụng các engine khác nhau.

Các engine:

```text
single
thread
process
```

### 10.2. File liên quan

```text
src/pipeline/benchmark_pipeline.py
```

### 10.3. Lệnh single-thread

```powershell
python main.py --mode benchmark --engine single --batch-size 32 --limit 50000
```

### 10.4. Lệnh multi-thread

```powershell
python main.py --mode benchmark --engine thread --workers 4 --batch-size 64 --limit 50000
```

### 10.5. Lệnh multi-process

```powershell
python main.py --mode benchmark --engine process --workers 4 --batch-size 32 --limit 50000
```

### 10.6. Kết quả đầu ra

```text
results/metrics/benchmark_results.csv
```

### 10.7. Chỉ số đánh giá

```text
Throughput
Average latency
P95 latency
Total time
CPU usage
Memory usage
```

---

## 11. Thực nghiệm 9 — Vẽ biểu đồ benchmark

### 11.1. Mục tiêu

Trực quan hóa kết quả benchmark để đưa vào báo cáo.

### 11.2. File liên quan

```text
src/evaluation/plot_benchmark.py
```

### 11.3. Lệnh chạy

```powershell
python main.py --mode plot
```

### 11.4. Kết quả đầu ra

```text
results/charts/throughput_comparison.png
results/charts/avg_latency_comparison.png
results/charts/p95_latency_comparison.png
results/charts/batch_size_vs_throughput.png
results/charts/worker_scalability.png
```

---

## 12. Cách nhận xét kết quả

### 12.1. Accuracy, Precision, Recall, F1-score

Nếu mô hình Random Forest đạt kết quả cao hơn Logistic Regression, có thể nhận xét:

```text
Random Forest cho kết quả tốt hơn vì có khả năng học các quan hệ phi tuyến giữa các feature mạng. Điều này phù hợp với dữ liệu IDS, trong đó hành vi tấn công thường không tuyến tính và phụ thuộc vào nhiều đặc trưng thống kê của flow.
```

### 12.2. Throughput

Nếu batch size lớn làm throughput tăng, có thể nhận xét:

```text
Khi tăng batch size, số lượng mẫu xử lý trong mỗi lần inference tăng lên, giúp giảm overhead gọi model nhiều lần. Vì vậy throughput có xu hướng tăng khi batch size lớn hơn.
```

### 12.3. Latency

Nếu latency thay đổi theo batch size, có thể nhận xét:

```text
Batch size lớn giúp tăng throughput nhưng có thể làm tăng thời gian chờ gom batch. Do đó cần chọn batch size cân bằng giữa throughput và latency.
```

### 12.4. Worker scalability

Nếu tăng worker nhưng hiệu năng không tăng tuyến tính, có thể nhận xét:

```text
Hiệu năng không tăng tuyến tính khi tăng worker do overhead quản lý thread/process, giới hạn CPU, tranh chấp tài nguyên và chi phí truyền dữ liệu giữa các tiến trình.
```

### 12.5. Dashboard

Có thể nhận xét:

```text
Dashboard giúp quan sát trạng thái hệ thống theo thời gian thực, bao gồm tổng số flow, cảnh báo, phân bố giao thức, độ trễ xử lý và tài nguyên hệ thống. Điều này hỗ trợ người quản trị mạng theo dõi và phản ứng nhanh với các dấu hiệu bất thường.
```

---

## 13. Kết luận thực nghiệm

Thông qua các thực nghiệm, hệ thống chứng minh được các khả năng chính:

```text
Huấn luyện được mô hình AI phát hiện bất thường mạng
Bắt packet trực tiếp từ card mạng thật
Gom packet thành flow
Xử lý flow bằng AI Worker Pool
Ghi log và cảnh báo bảo mật
Hiển thị dashboard trực quan
Đánh giá được throughput, latency và khả năng mở rộng
```

Các kết quả này cho thấy hệ thống phù hợp với mục tiêu xây dựng một mô hình giám sát mạng doanh nghiệp sử dụng AI và xử lý đa luồng đáp ứng thời gian thực.
