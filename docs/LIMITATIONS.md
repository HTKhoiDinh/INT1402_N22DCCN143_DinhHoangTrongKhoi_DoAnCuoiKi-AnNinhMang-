# Hạn chế và hướng phát triển

## 1. Hạn chế của hệ thống

### 1.1. Hạn chế về dataset

Hệ thống sử dụng bộ dữ liệu CICIDS2017 để huấn luyện mô hình phát hiện bất thường mạng. Đây là bộ dữ liệu phổ biến trong lĩnh vực IDS/NIDS, tuy nhiên vẫn tồn tại một số hạn chế:

```text
Dữ liệu không phản ánh đầy đủ mọi kiểu tấn công hiện đại.
Một số hành vi mạng trong dataset có thể khác với môi trường doanh nghiệp thực tế.
Dataset có thể bị mất cân bằng giữa lưu lượng BENIGN và ATTACK.
Một số feature trong dataset được tạo sẵn bằng công cụ offline, khó tái hiện hoàn toàn trong realtime.
```

Vì vậy, kết quả mô hình trên dataset có thể cao, nhưng khi triển khai thực tế cần tiếp tục đánh giá thêm trên dữ liệu mạng thật của doanh nghiệp.

---

### 1.2. Hạn chế về trích xuất feature realtime

Hệ thống đã xây dựng Flow Builder để gom packet thành flow và trích xuất các đặc trưng thống kê. Tuy nhiên, một số feature phức tạp của CICFlowMeter chưa được tái hiện đầy đủ.

Các feature realtime hiện tại tập trung vào:

```text
Flow Duration
Packet Count
Byte Count
Packet Length Statistics
Flow IAT
TCP Flags
Subflow Statistics
```

Một số feature nâng cao như Active/Idle time hoặc các thống kê rất chi tiết khác chưa được triển khai đầy đủ.

---

### 1.3. Hạn chế về phát hiện tấn công trong môi trường thật

Trong môi trường demo cá nhân, lưu lượng mạng chủ yếu là web, DNS, ICMP hoặc HTTPS thông thường. Do đó, hệ thống thường phân loại là BENIGN.

Việc tạo traffic tấn công thật không được thực hiện để đảm bảo an toàn và tránh ảnh hưởng đến hệ thống bên ngoài.

Vì vậy, đồ án sử dụng thêm module demo alerts để kiểm tra Alert Engine và Dashboard.

File liên quan:

```text
src/testing/generate_demo_alerts.py
```

---

### 1.4. Hạn chế về GPU scheduling

Hệ thống hiện tại tập trung vào CPU scheduling thông qua:

```text
Single-thread
Multi-thread
Multi-process
AI Worker Pool
Batch inference
Queue buffer
```

GPU inference chưa được triển khai trong phiên bản hiện tại do giới hạn phần cứng và phạm vi đồ án.

Trong báo cáo có thể trình bày rằng GPU scheduling là hướng mở rộng, có thể tích hợp bằng PyTorch, TensorFlow hoặc RAPIDS cuML khi triển khai trên máy chủ có GPU phù hợp.

---

### 1.5. Hạn chế về lưu trữ dữ liệu

Hiện tại hệ thống ghi log ra file CSV:

```text
results/logs/enterprise_events.csv
results/logs/security_alerts.csv
```

Cách này đơn giản và phù hợp với demo, nhưng chưa tối ưu cho môi trường doanh nghiệp lớn vì:

```text
File CSV có thể tăng kích thước nhanh.
Không hỗ trợ truy vấn phức tạp.
Không có cơ chế phân quyền truy cập log.
Không có cơ chế backup hoặc xoay vòng log tự động.
```

---

### 1.6. Hạn chế về dashboard

Dashboard hiện tại đọc dữ liệu từ file CSV và hiển thị bằng Streamlit. Cách này phù hợp với đồ án và demo nhanh, nhưng chưa phải kiến trúc tối ưu cho hệ thống production.

Một số hạn chế:

```text
Chưa có cơ chế đăng nhập người dùng.
Chưa có phân quyền quản trị viên.
Chưa có realtime push bằng WebSocket.
Chưa có database backend.
Chưa có hệ thống thông báo qua email hoặc Telegram.
```

---

### 1.7. Hạn chế về triển khai

Hệ thống hiện chạy trực tiếp trên máy cá nhân Windows với Python virtual environment.

Một số hạn chế triển khai:

```text
Chưa đóng gói bằng Docker.
Chưa có file docker-compose.
Chưa triển khai trên server riêng.
Chưa có service chạy nền.
Chưa tích hợp CI/CD.
```

---

## 2. Hướng phát triển

### 2.1. Tích hợp CICFlowMeter online

Trong tương lai, hệ thống có thể tích hợp CICFlowMeter hoặc xây dựng Flow Builder đầy đủ hơn để trích xuất feature sát hơn với dataset CICIDS2017.

Mục tiêu:

```text
Tăng độ tương thích giữa feature huấn luyện và feature realtime.
Tái hiện đầy đủ hơn các đặc trưng flow.
Cải thiện độ tin cậy khi phát hiện bất thường.
```

---

### 2.2. Phân loại multi-class attack

Phiên bản hiện tại phân loại nhị phân:

```text
BENIGN
ATTACK
```

Hướng phát triển là phân loại nhiều loại tấn công khác nhau:

```text
DDoS
PortScan
Botnet
Brute Force
Web Attack
Infiltration
DoS
```

Điều này giúp hệ thống không chỉ phát hiện bất thường mà còn nhận diện loại tấn công cụ thể.

---

### 2.3. Tích hợp GPU inference

Có thể mở rộng hệ thống để sử dụng GPU nhằm tăng tốc inference cho lưu lượng lớn.

Một số hướng triển khai:

```text
PyTorch model trên CUDA
TensorFlow GPU
RAPIDS cuML
ONNX Runtime GPU
```

Khi đó hệ thống có thể bổ sung GPU scheduling để phân phối batch inference giữa CPU và GPU.

---

### 2.4. Tích hợp database

Thay vì lưu log bằng CSV, hệ thống có thể lưu vào database:

```text
PostgreSQL
MySQL
MongoDB
Elasticsearch
```

Lợi ích:

```text
Truy vấn nhanh hơn
Lưu trữ lâu dài
Dễ lọc theo IP, port, protocol, severity
Dễ tích hợp dashboard nâng cao
Dễ phân quyền và backup
```

---

### 2.5. Tích hợp SIEM

Hệ thống có thể tích hợp với các nền tảng SIEM như:

```text
ELK Stack
Splunk
Wazuh
Graylog
```

Lợi ích:

```text
Quản lý log tập trung
Phân tích sự kiện bảo mật
Tương quan nhiều nguồn dữ liệu
Tăng khả năng giám sát doanh nghiệp
```

---

### 2.6. Bổ sung cảnh báo tự động

Phiên bản hiện tại hiển thị cảnh báo trên dashboard. Hướng phát triển có thể thêm:

```text
Email alert
Telegram bot
Discord webhook
Slack webhook
SMS alert
```

Khi phát hiện cảnh báo HIGH, hệ thống có thể gửi thông báo ngay cho quản trị viên.

---

### 2.7. Đóng gói Docker

Hệ thống có thể được đóng gói bằng Docker để dễ triển khai.

Các thành phần có thể tách ra:

```text
AI Monitoring Service
Dashboard Service
Database Service
Message Queue Service
```

Có thể dùng `docker-compose.yml` để chạy toàn bộ hệ thống bằng một lệnh.

---

### 2.8. Tối ưu hiệu năng

Một số hướng tối ưu:

```text
Tối ưu Flow Builder
Giảm overhead queue
Tối ưu batch inference
Dùng multiprocessing phù hợp hơn
Dùng shared memory cho dữ liệu lớn
Giảm thời gian ghi log
Tối ưu dashboard đọc dữ liệu
```

---

## 3. Kết luận

Mặc dù còn một số hạn chế, hệ thống đã đáp ứng được các mục tiêu chính của đồ án:

```text
Bắt packet trực tiếp từ card mạng
Gom packet thành flow
Trích xuất feature realtime
Ứng dụng AI để phân loại BENIGN/ATTACK
Xử lý đa luồng bằng worker pool
Ghi log sự kiện và cảnh báo
Hiển thị dashboard trực quan
Benchmark throughput và latency
```

Các hạn chế hiện tại là hợp lý trong phạm vi đồ án cuối kì và có thể được phát triển thêm trong các phiên bản sau để tiến gần hơn tới hệ thống giám sát mạng doanh nghiệp thực tế.
