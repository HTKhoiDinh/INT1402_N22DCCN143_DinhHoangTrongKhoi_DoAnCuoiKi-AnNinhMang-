import os
import csv
import time
import queue
import argparse
import threading
from datetime import datetime

from scapy.all import sniff, IP, TCP, UDP, ICMP

from src.inference.predictor import AIPredictor


LOG_FILE = "results/logs/live_predictions.csv"


def ensure_log_file():
    os.makedirs("results/logs", exist_ok=True)

    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "time",
                "src_ip",
                "dst_ip",
                "src_port",
                "dst_port",
                "protocol",
                "packet_length",
                "prediction",
                "label",
                "confidence",
                "latency_ms"
            ])


def extract_packet_features(packet):
    features = {
        "capture_time": time.time(),
        "packet_length": len(packet),
        "src_ip": "",
        "dst_ip": "",
        "src_port": 0,
        "dst_port": 0,
        "protocol_num": 0,
        "protocol_name": "OTHER",
        "tcp_flags": 0
    }

    if IP in packet:
        features["src_ip"] = packet[IP].src
        features["dst_ip"] = packet[IP].dst
        features["protocol_num"] = packet[IP].proto

        if TCP in packet:
            features["protocol_name"] = "TCP"
            features["src_port"] = int(packet[TCP].sport)
            features["dst_port"] = int(packet[TCP].dport)
            features["tcp_flags"] = int(packet[TCP].flags)

        elif UDP in packet:
            features["protocol_name"] = "UDP"
            features["src_port"] = int(packet[UDP].sport)
            features["dst_port"] = int(packet[UDP].dport)

        elif ICMP in packet:
            features["protocol_name"] = "ICMP"

        else:
            features["protocol_name"] = str(packet[IP].proto)

    return features


def map_packet_to_model_features(packet_features):
    """
    Mapping packet-level feature sang một phần flow-level feature của CICIDS2017.

    Lưu ý:
    - Model được train bằng flow feature CICIDS2017.
    - Realtime demo đang trích xuất feature cơ bản từ packet.
    - Các feature thiếu sẽ được AIPredictor tự điền 0.
    """

    length = packet_features.get("packet_length", 0)
    dst_port = packet_features.get("dst_port", 0)
    protocol_num = packet_features.get("protocol_num", 0)

    model_features = {
        "Destination Port": dst_port,
        "Protocol": protocol_num,

        "Flow Duration": 1,

        "Total Fwd Packets": 1,
        "Total Backward Packets": 0,

        "Total Length of Fwd Packets": length,
        "Total Length of Bwd Packets": 0,

        "Fwd Packet Length Max": length,
        "Fwd Packet Length Min": length,
        "Fwd Packet Length Mean": length,
        "Fwd Packet Length Std": 0,

        "Bwd Packet Length Max": 0,
        "Bwd Packet Length Min": 0,
        "Bwd Packet Length Mean": 0,
        "Bwd Packet Length Std": 0,

        "Flow Bytes/s": length,
        "Flow Packets/s": 1,

        "Flow IAT Mean": 0,
        "Flow IAT Std": 0,
        "Flow IAT Max": 0,
        "Flow IAT Min": 0,

        "Fwd IAT Total": 0,
        "Fwd IAT Mean": 0,
        "Fwd IAT Std": 0,
        "Fwd IAT Max": 0,
        "Fwd IAT Min": 0,

        "Bwd IAT Total": 0,
        "Bwd IAT Mean": 0,
        "Bwd IAT Std": 0,
        "Bwd IAT Max": 0,
        "Bwd IAT Min": 0,

        "FIN Flag Count": 1 if packet_features.get("tcp_flags", 0) & 0x01 else 0,
        "SYN Flag Count": 1 if packet_features.get("tcp_flags", 0) & 0x02 else 0,
        "RST Flag Count": 1 if packet_features.get("tcp_flags", 0) & 0x04 else 0,
        "PSH Flag Count": 1 if packet_features.get("tcp_flags", 0) & 0x08 else 0,
        "ACK Flag Count": 1 if packet_features.get("tcp_flags", 0) & 0x10 else 0,
        "URG Flag Count": 1 if packet_features.get("tcp_flags", 0) & 0x20 else 0,

        "Packet Length Min": length,
        "Packet Length Max": length,
        "Packet Length Mean": length,
        "Packet Length Std": 0,
        "Packet Length Variance": 0,

        "Average Packet Size": length,
        "Avg Fwd Segment Size": length,
        "Avg Bwd Segment Size": 0,

        "Subflow Fwd Packets": 1,
        "Subflow Fwd Bytes": length,
        "Subflow Bwd Packets": 0,
        "Subflow Bwd Bytes": 0
    }

    return model_features


class PacketProducer(threading.Thread):
    def __init__(self, interface_name, packet_queue, stop_event, count=0):
        super().__init__(daemon=True)
        self.interface_name = interface_name
        self.packet_queue = packet_queue
        self.stop_event = stop_event
        self.count = count
        self.captured = 0
        self.dropped = 0

    def handle_packet(self, packet):
        packet_features = extract_packet_features(packet)

        try:
            self.packet_queue.put_nowait(packet_features)
            self.captured += 1
        except queue.Full:
            self.dropped += 1

    def run(self):
        print("========== PRODUCER START ==========")
        print(f"Interface : {self.interface_name}")
        print(f"Count     : {self.count}")
        print("====================================")

        try:
            sniff(
                iface=self.interface_name,
                prn=self.handle_packet,
                store=False,
                count=self.count
            )
        except Exception as e:
            print(f"[ERROR] Producer lỗi: {e}")

        self.stop_event.set()

        print("\n========== PRODUCER STOP ==========")
        print(f"Captured packets: {self.captured}")
        print(f"Dropped packets : {self.dropped}")


class AIConsumer(threading.Thread):
    def __init__(self, consumer_id, packet_queue, stop_event, batch_size=16):
        super().__init__(daemon=True)
        self.consumer_id = consumer_id
        self.packet_queue = packet_queue
        self.stop_event = stop_event
        self.batch_size = batch_size
        self.predictor = AIPredictor()
        self.total_processed = 0
        self.attack_count = 0
        self.benign_count = 0

    def get_batch(self):
        batch_packets = []

        while len(batch_packets) < self.batch_size:
            try:
                item = self.packet_queue.get(timeout=0.5)
                batch_packets.append(item)
            except queue.Empty:
                break

        return batch_packets

    def write_log(self, packet_features, result, latency_ms):
        with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                packet_features.get("src_ip", ""),
                packet_features.get("dst_ip", ""),
                packet_features.get("src_port", 0),
                packet_features.get("dst_port", 0),
                packet_features.get("protocol_name", "OTHER"),
                packet_features.get("packet_length", 0),
                result.get("prediction", ""),
                result.get("label", ""),
                result.get("confidence", ""),
                latency_ms
            ])

    def run(self):
        print(f"[CONSUMER-{self.consumer_id}] Start")

        while not self.stop_event.is_set() or not self.packet_queue.empty():
            batch_packets = self.get_batch()

            if not batch_packets:
                continue

            model_features_batch = [
                map_packet_to_model_features(pkt)
                for pkt in batch_packets
            ]

            results = self.predictor.predict_batch(model_features_batch)

            now = time.time()

            for packet_features, result in zip(batch_packets, results):
                latency_ms = (now - packet_features["capture_time"]) * 1000

                self.total_processed += 1

                if result["label"] == "ATTACK":
                    self.attack_count += 1
                else:
                    self.benign_count += 1

                self.write_log(packet_features, result, latency_ms)

                print(
                    f"[CONSUMER-{self.consumer_id}] "
                    f"{packet_features.get('protocol_name')} | "
                    f"{packet_features.get('src_ip')}:{packet_features.get('src_port')} -> "
                    f"{packet_features.get('dst_ip')}:{packet_features.get('dst_port')} | "
                    f"len={packet_features.get('packet_length')} | "
                    f"label={result['label']} | "
                    f"conf={result['confidence']:.2f} | "
                    f"latency={latency_ms:.2f}ms"
                )

        print(f"\n[CONSUMER-{self.consumer_id}] Stop")
        print(f"Processed: {self.total_processed}")
        print(f"BENIGN   : {self.benign_count}")
        print(f"ATTACK   : {self.attack_count}")


def run_live_monitor(interface_name, count, workers, batch_size, queue_size):
    ensure_log_file()

    packet_queue = queue.Queue(maxsize=queue_size)
    stop_event = threading.Event()

    producer = PacketProducer(
        interface_name=interface_name,
        packet_queue=packet_queue,
        stop_event=stop_event,
        count=count
    )

    consumers = []

    for i in range(workers):
        consumer = AIConsumer(
            consumer_id=i + 1,
            packet_queue=packet_queue,
            stop_event=stop_event,
            batch_size=batch_size
        )
        consumers.append(consumer)

    start_time = time.perf_counter()

    for consumer in consumers:
        consumer.start()

    producer.start()

    try:
        producer.join()

        for consumer in consumers:
            consumer.join()

    except KeyboardInterrupt:
        print("\n[STOP] Người dùng dừng chương trình")
        stop_event.set()

    total_time = time.perf_counter() - start_time
    total_processed = sum(c.total_processed for c in consumers)
    total_attack = sum(c.attack_count for c in consumers)
    total_benign = sum(c.benign_count for c in consumers)

    throughput = total_processed / total_time if total_time > 0 else 0

    print("\n========== LIVE MONITOR SUMMARY ==========")
    print(f"Total time     : {total_time:.2f}s")
    print(f"Total processed: {total_processed}")
    print(f"BENIGN         : {total_benign}")
    print(f"ATTACK         : {total_attack}")
    print(f"Throughput     : {throughput:.2f} packets/sec")
    print(f"Log file       : {LOG_FILE}")


def main():
    parser = argparse.ArgumentParser(description="Realtime AI Network Monitoring Pipeline")

    parser.add_argument(
        "--interface",
        required=True,
        help="Interface cần capture"
    )

    parser.add_argument(
        "--count",
        type=int,
        default=100,
        help="Số packet cần capture. Dùng 0 để chạy liên tục."
    )

    parser.add_argument(
        "--workers",
        type=int,
        default=2,
        help="Số AI consumer worker"
    )

    parser.add_argument(
        "--batch-size",
        type=int,
        default=16,
        help="Batch size cho AI inference"
    )

    parser.add_argument(
        "--queue-size",
        type=int,
        default=5000,
        help="Kích thước queue buffer"
    )

    args = parser.parse_args()

    run_live_monitor(
        interface_name=args.interface,
        count=args.count,
        workers=args.workers,
        batch_size=args.batch_size,
        queue_size=args.queue_size
    )


if __name__ == "__main__":
    main()