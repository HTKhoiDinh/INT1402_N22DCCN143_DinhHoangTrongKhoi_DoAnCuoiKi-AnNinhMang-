#  Hệ thống giám sát mạng doanh nghiệp sử dụng AI và xử lý đa luồng đáp ứng thời gian thực

## 1. Giới thiệu

Đây là hệ thống giám sát mạng thời gian thực sử dụng trí tuệ nhân tạo và kiến trúc xử lý song song. Hệ thống có khả năng bắt gói tin trực tiếp từ card mạng, đưa dữ liệu vào hàng đợi trung gian, trích xuất đặc trưng, thực hiện suy luận bằng mô hình AI và ghi nhận kết quả giám sát.

Đề tài tập trung vào các nội dung chính:

* Packet capture trực tiếp từ Network Interface Card.
* Kiến trúc Producer-Consumer.
* Queue buffer để điều phối dữ liệu.
* AI inference bằng mô hình Machine Learning.
* So sánh hiệu năng Single-thread, Multi-thread và Multi-process.
* Đánh giá Throughput, Latency và Scalability.
* Dashboard trực quan bằng Streamlit.

---

## 2. Công nghệ sử dụng

| Thành phần          | Công nghệ                               |
| ------------------- | --------------------------------------- |
| Ngôn ngữ lập trình  | Python 3.12                             |
| AI/Machine Learning | Scikit-learn                            |
| Dataset             | CICIDS2017                              |
| Packet Capture      | Scapy + Npcap                           |
| Xử lý song song     | ThreadPoolExecutor, ProcessPoolExecutor |
| Dashboard           | Streamlit, Plotly                       |
| Đánh giá hiệu năng  | psutil, pandas, matplotlib              |
| Mô hình AI          | Logistic Regression, Random Forest      |

---

## 3. Cấu trúc thư mục

```text
AI_Network_Monitoring/
│
├── dataset/
│   ├── raw/
│   ├── processed/
│   └── sample/
│
├── models/
│   ├── lr_model.pkl
│   ├── rf_model.pkl
│   ├── scaler.pkl
│   └── selected_features.json
│
├── results/
│   ├── charts/
│   ├── logs/
│   ├── metrics/
│   └── reports/
│
├── src/
│   ├── capture/
│   ├── config/
│   ├── dashboard/
│   ├── data/
│   ├── evaluation/
│   ├── features/
│   ├── inference/
│   ├── pipeline/
│   └── training/
│
├── main.py
├── requirements.txt
└── README.md
```

---

## 4. Dataset

Hệ thống sử dụng dataset CICIDS2017, cụ thể là các file CSV trong bộ MachineLearningCSV.

Các file CSV được đặt tại:

```text
dataset/raw/
```

Ví dụ:

```text
Monday-WorkingHours.pcap_ISCX.csv
Tuesday-WorkingHours.pcap_ISCX.csv
Wednesday-workingHours.pcap_ISCX.csv
Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv
Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv
```

Dữ liệu được chuyển về bài toán phân loại nhị phân:

```text
BENIGN = 0
ATTACK = 1
```

---

## 5. Cài đặt môi trường

Tạo môi trường ảo bằng Python 3.12:

```powershell
py -3.12 -m venv venv
```

Kích hoạt môi trường ảo:

```powershell
.\venv\Scripts\activate
```

Cài thư viện:

```powershell
pip install -r requirements.txt
```

---

## 6. Tiền xử lý dữ liệu

Chạy lệnh:

```powershell
python main.py --mode preprocess
```

Kết quả sinh ra:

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

## 7. Huấn luyện mô hình AI

Chạy lệnh:

```powershell
python main.py --mode train
```

Hệ thống huấn luyện hai mô hình:

```text
Logistic Regression
Random Forest
```

Kết quả sinh ra:

```text
models/lr_model.pkl
models/rf_model.pkl
results/metrics/logistic_regression_metrics.csv
results/metrics/random_forest_metrics.csv
results/charts/logistic_regression_confusion_matrix.png
results/charts/random_forest_confusion_matrix.png
```

---

## 8. Benchmark hiệu năng

### Single-thread

```powershell
python main.py --mode benchmark --engine single --batch-size 32 --limit 50000
```

### Multi-thread

```powershell
python main.py --mode benchmark --engine thread --workers 4 --batch-size 64 --limit 50000
```

### Multi-process

```powershell
python main.py --mode benchmark --engine process --workers 4 --batch-size 32 --limit 50000
```

Kết quả được lưu tại:

```text
results/metrics/benchmark_results.csv
```

---

## 9. Vẽ biểu đồ đánh giá

Chạy lệnh:

```powershell
python main.py --mode plot
```

Kết quả sinh ra:

```text
results/charts/throughput_comparison.png
results/charts/avg_latency_comparison.png
results/charts/p95_latency_comparison.png
results/charts/batch_size_vs_throughput.png
results/charts/worker_scalability.png
```

---

## 10. Packet Capture trực tiếp từ NIC

Liệt kê interface:

```powershell
python main.py --mode list-interfaces
```

Capture thử packet:

```powershell
python main.py --mode capture --interface "\Device\NPF_{INTERFACE_ID}" --count 20
```

---

## 11. Realtime AI Monitoring

Chạy hệ thống giám sát thời gian thực:

```powershell
python main.py --mode live --interface "\Device\NPF_{INTERFACE_ID}" --count 300 --workers 2 --batch-size 16
```

Pipeline hoạt động theo kiến trúc:

```text
Packet Capture Producer
→ Queue Buffer
→ AI Consumer Worker
→ Feature Mapping
→ AI Inference
→ Realtime Log
```

Log realtime được lưu tại:

```text
results/logs/live_predictions.csv
```

---

## 12. Dashboard

Chạy dashboard:

```powershell
python main.py --mode dashboard
```

Hoặc:

```powershell
streamlit run src/dashboard/app.py
```

Dashboard hiển thị:

```text
Total Packets
BENIGN / ATTACK
Average Latency
P95 Latency
Protocol Distribution
Latency over Time
Latest Packets
Benchmark Throughput
Benchmark Latency
System Resource
```

---

## 13. Kết quả đạt được

Hệ thống đã hoàn thành các yêu cầu chính của đề tài:

* Bắt gói tin trực tiếp từ NIC.
* Xây dựng kiến trúc Producer-Consumer.
* Sử dụng Queue Buffer.
* Trích xuất đặc trưng từ packet.
* Thực hiện AI inference.
* Hỗ trợ batch inference.
* So sánh Single-thread, Multi-thread và Multi-process.
* Đánh giá throughput, latency và scalability.
* Có dashboard giám sát realtime.
* Có biểu đồ và log phục vụ báo cáo.

---

## 14. Hạn chế

Mô hình AI được huấn luyện bằng flow feature của CICIDS2017. Trong phần realtime demo, hệ thống bắt từng packet trực tiếp từ NIC và ánh xạ sang một phần đặc trưng tương ứng. Vì vậy kết quả realtime chủ yếu dùng để chứng minh pipeline hoạt động thời gian thực.

Hướng phát triển tiếp theo là tích hợp flow aggregator hoặc CICFlowMeter online để đồng nhất hoàn toàn feature giữa giai đoạn training và realtime inference.

---

## 15. Hướng phát triển

* Tích hợp CICFlowMeter online.
* Bổ sung replay PCAP attack bằng tcpreplay.
* Hỗ trợ phân loại multi-class attack.
* Tối ưu GPU inference với PyTorch.
* Tích hợp cảnh báo qua email hoặc Telegram.
* Kết nối dashboard với database.
* Triển khai bằng Docker.
