import os
import csv
import time
import queue
import argparse
import threading
from datetime import datetime

from scapy.all import sniff

from src.features.flow_builder import FlowBuilder
from src.inference.realtime_predictor import RealtimeAIPredictor


ENTERPRISE_LOG = "results/logs/enterprise_events.csv"
SECURITY_ALERT_LOG = "results/logs/security_alerts.csv"


def ensure_log_files():
    os.makedirs("results/logs", exist_ok=True)

    if not os.path.exists(ENTERPRISE_LOG):
        with open(ENTERPRISE_LOG, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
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

    if not os.path.exists(SECURITY_ALERT_LOG):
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


def classify_severity(result, metadata):
    """
    Alert Engine đơn giản:
    - BENIGN: NORMAL
    - ATTACK confidence cao: HIGH
    - ATTACK confidence vừa: MEDIUM
    - ATTACK confidence thấp: LOW
    """

    label = result["label"]
    confidence = result["confidence"]

    if label == "BENIGN":
        return "NORMAL", "Traffic classified as benign"

    if confidence >= 0.95:
        return "HIGH", "High-confidence attack detected"

    if confidence >= 0.80:
        return "MEDIUM", "Medium-confidence attack detected"

    return "LOW", "Low-confidence suspicious traffic"


def write_enterprise_log(metadata, result, severity, latency_ms, log_lock):
    with log_lock:
        with open(ENTERPRISE_LOG, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                metadata.get("src_ip", ""),
                metadata.get("dst_ip", ""),
                metadata.get("src_port", 0),
                metadata.get("dst_port", 0),
                metadata.get("protocol", ""),
                metadata.get("total_packets", 0),
                metadata.get("total_bytes", 0),
                metadata.get("duration_ms", 0),
                result.get("prediction", ""),
                result.get("label", ""),
                result.get("confidence", ""),
                severity,
                latency_ms
            ])


def write_security_alert(metadata, result, severity, reason, log_lock):
    if severity == "NORMAL":
        return

    with log_lock:
        with open(SECURITY_ALERT_LOG, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                severity,
                metadata.get("src_ip", ""),
                metadata.get("dst_ip", ""),
                metadata.get("src_port", 0),
                metadata.get("dst_port", 0),
                metadata.get("protocol", ""),
                metadata.get("total_packets", 0),
                metadata.get("total_bytes", 0),
                metadata.get("duration_ms", 0),
                result.get("label", ""),
                result.get("confidence", ""),
                reason
            ])


class PacketProducer(threading.Thread):
    def __init__(self, interface_name, packet_queue, producer_done_event, count=0):
        super().__init__(daemon=True)
        self.interface_name = interface_name
        self.packet_queue = packet_queue
        self.producer_done_event = producer_done_event
        self.count = count

        self.captured = 0
        self.dropped = 0

    def handle_packet(self, packet):
        try:
            self.packet_queue.put_nowait(packet)
            self.captured += 1
        except queue.Full:
            self.dropped += 1

    def run(self):
        print("\n========== PACKET PRODUCER START ==========")
        print(f"Interface: {self.interface_name}")
        print(f"Count    : {self.count}")
        print("===========================================")

        try:
            sniff(
                iface=self.interface_name,
                prn=self.handle_packet,
                store=False,
                count=self.count
            )
        except Exception as e:
            print(f"[ERROR] PacketProducer lỗi: {e}")

        self.producer_done_event.set()

        print("\n========== PACKET PRODUCER STOP ==========")
        print(f"Captured packets: {self.captured}")
        print(f"Dropped packets : {self.dropped}")


class FlowBuilderConsumer(threading.Thread):
    def __init__(
        self,
        packet_queue,
        flow_queue,
        producer_done_event,
        flow_done_event,
        flow_timeout=3.0,
        min_packets=1
    ):
        super().__init__(daemon=True)

        self.packet_queue = packet_queue
        self.flow_queue = flow_queue
        self.producer_done_event = producer_done_event
        self.flow_done_event = flow_done_event

        self.flow_builder = FlowBuilder(
            flow_timeout=flow_timeout,
            min_packets=min_packets
        )

        self.total_packets_processed = 0
        self.total_flows_created = 0
        self.dropped_flows = 0

    def push_completed_flows(self, completed_flows):
        for flow in completed_flows:
            flow["created_time"] = time.time()

            try:
                self.flow_queue.put_nowait(flow)
                self.total_flows_created += 1
            except queue.Full:
                self.dropped_flows += 1

    def run(self):
        print("\n========== FLOW BUILDER CONSUMER START ==========")

        last_flush_time = time.time()

        while not self.producer_done_event.is_set() or not self.packet_queue.empty():
            try:
                packet = self.packet_queue.get(timeout=0.5)
                self.flow_builder.add_packet(packet)
                self.total_packets_processed += 1
            except queue.Empty:
                pass

            now = time.time()

            if now - last_flush_time >= 0.5:
                expired_flows = self.flow_builder.flush_expired_flows()
                self.push_completed_flows(expired_flows)
                last_flush_time = now

        remaining_flows = self.flow_builder.flush_all()
        self.push_completed_flows(remaining_flows)

        self.flow_done_event.set()

        print("\n========== FLOW BUILDER CONSUMER STOP ==========")
        print(f"Packets processed: {self.total_packets_processed}")
        print(f"Flows created    : {self.total_flows_created}")
        print(f"Dropped flows    : {self.dropped_flows}")


class AIWorker(threading.Thread):
    def __init__(
        self,
        worker_id,
        flow_queue,
        flow_done_event,
        batch_size,
        log_lock,
        stats
    ):
        super().__init__(daemon=True)

        self.worker_id = worker_id
        self.flow_queue = flow_queue
        self.flow_done_event = flow_done_event
        self.batch_size = batch_size
        self.log_lock = log_lock
        self.stats = stats

        self.predictor = RealtimeAIPredictor()

    def get_batch(self):
        batch = []

        while len(batch) < self.batch_size:
            try:
                item = self.flow_queue.get(timeout=0.5)
                batch.append(item)
            except queue.Empty:
                break

        return batch

    def run(self):
        print(f"\n========== AI WORKER-{self.worker_id} START ==========")

        while not self.flow_done_event.is_set() or not self.flow_queue.empty():
            batch_flows = self.get_batch()

            if not batch_flows:
                continue

            feature_batch = [flow["features"] for flow in batch_flows]

            start_predict = time.perf_counter()
            results = self.predictor.predict_batch(feature_batch)
            predict_time = time.perf_counter() - start_predict

            now = time.time()

            for flow, result in zip(batch_flows, results):
                metadata = flow["metadata"]

                created_time = flow.get("created_time", now)
                latency_ms = (now - created_time) * 1000

                severity, reason = classify_severity(result, metadata)

                write_enterprise_log(
                    metadata=metadata,
                    result=result,
                    severity=severity,
                    latency_ms=latency_ms,
                    log_lock=self.log_lock
                )

                write_security_alert(
                    metadata=metadata,
                    result=result,
                    severity=severity,
                    reason=reason,
                    log_lock=self.log_lock
                )

                with self.stats["lock"]:
                    self.stats["total_flows"] += 1

                    if result["label"] == "ATTACK":
                        self.stats["attack_flows"] += 1
                    else:
                        self.stats["benign_flows"] += 1

                    if severity == "HIGH":
                        self.stats["high_alerts"] += 1
                    elif severity == "MEDIUM":
                        self.stats["medium_alerts"] += 1
                    elif severity == "LOW":
                        self.stats["low_alerts"] += 1

                print(
                    f"[AI-{self.worker_id}] "
                    f"{metadata['src_ip']}:{metadata['src_port']} -> "
                    f"{metadata['dst_ip']}:{metadata['dst_port']} | "
                    f"{metadata['protocol']} | "
                    f"pkts={metadata['total_packets']} | "
                    f"bytes={metadata['total_bytes']} | "
                    f"label={result['label']} | "
                    f"conf={result['confidence']:.2f} | "
                    f"severity={severity} | "
                    f"latency={latency_ms:.2f}ms"
                )

            with self.stats["lock"]:
                self.stats["total_prediction_time"] += predict_time

        print(f"\n========== AI WORKER-{self.worker_id} STOP ==========")


def run_enterprise_monitor(
    interface_name,
    count,
    workers,
    batch_size,
    packet_queue_size,
    flow_queue_size,
    flow_timeout,
    min_packets
):
    ensure_log_files()

    packet_queue = queue.Queue(maxsize=packet_queue_size)
    flow_queue = queue.Queue(maxsize=flow_queue_size)

    producer_done_event = threading.Event()
    flow_done_event = threading.Event()

    log_lock = threading.Lock()

    stats = {
        "lock": threading.Lock(),
        "total_flows": 0,
        "benign_flows": 0,
        "attack_flows": 0,
        "high_alerts": 0,
        "medium_alerts": 0,
        "low_alerts": 0,
        "total_prediction_time": 0.0
    }

    producer = PacketProducer(
        interface_name=interface_name,
        packet_queue=packet_queue,
        producer_done_event=producer_done_event,
        count=count
    )

    flow_builder_consumer = FlowBuilderConsumer(
        packet_queue=packet_queue,
        flow_queue=flow_queue,
        producer_done_event=producer_done_event,
        flow_done_event=flow_done_event,
        flow_timeout=flow_timeout,
        min_packets=min_packets
    )

    ai_workers = []

    for i in range(workers):
        worker = AIWorker(
            worker_id=i + 1,
            flow_queue=flow_queue,
            flow_done_event=flow_done_event,
            batch_size=batch_size,
            log_lock=log_lock,
            stats=stats
        )
        ai_workers.append(worker)

    print("\n========== ENTERPRISE AI MONITOR START ==========")
    print(f"Interface         : {interface_name}")
    print(f"Packet count      : {count}")
    print(f"AI workers        : {workers}")
    print(f"Batch size        : {batch_size}")
    print(f"Packet queue size : {packet_queue_size}")
    print(f"Flow queue size   : {flow_queue_size}")
    print(f"Flow timeout      : {flow_timeout}s")
    print(f"Min packets/flow  : {min_packets}")
    print("=================================================")

    start_time = time.perf_counter()

    for worker in ai_workers:
        worker.start()

    flow_builder_consumer.start()
    producer.start()

    try:
        producer.join()
        flow_builder_consumer.join()

        for worker in ai_workers:
            worker.join()

    except KeyboardInterrupt:
        print("\n[STOP] Người dùng dừng hệ thống")
        producer_done_event.set()
        flow_done_event.set()

    total_time = time.perf_counter() - start_time

    with stats["lock"]:
        total_flows = stats["total_flows"]
        benign_flows = stats["benign_flows"]
        attack_flows = stats["attack_flows"]
        high_alerts = stats["high_alerts"]
        medium_alerts = stats["medium_alerts"]
        low_alerts = stats["low_alerts"]
        total_prediction_time = stats["total_prediction_time"]

    throughput = total_flows / total_time if total_time > 0 else 0
    avg_prediction_time_ms = (
        total_prediction_time / total_flows * 1000
        if total_flows > 0
        else 0
    )

    print("\n========== ENTERPRISE AI MONITOR SUMMARY ==========")
    print(f"Total time             : {total_time:.2f}s")
    print(f"Total flows processed  : {total_flows}")
    print(f"BENIGN flows           : {benign_flows}")
    print(f"ATTACK flows           : {attack_flows}")
    print(f"HIGH alerts            : {high_alerts}")
    print(f"MEDIUM alerts          : {medium_alerts}")
    print(f"LOW alerts             : {low_alerts}")
    print(f"Throughput             : {throughput:.2f} flows/sec")
    print(f"Avg prediction time    : {avg_prediction_time_ms:.4f} ms/flow")
    print(f"Enterprise log         : {ENTERPRISE_LOG}")
    print(f"Security alert log     : {SECURITY_ALERT_LOG}")
    print("===================================================")


def main():
    parser = argparse.ArgumentParser(
        description="Enterprise AI-Based Network Monitoring System"
    )

    parser.add_argument(
        "--interface",
        required=True,
        help="Interface dùng để capture packet"
    )

    parser.add_argument(
        "--count",
        type=int,
        default=500,
        help="Số packet cần capture. Dùng 0 để chạy liên tục."
    )

    parser.add_argument(
        "--workers",
        type=int,
        default=2,
        help="Số AI worker"
    )

    parser.add_argument(
        "--batch-size",
        type=int,
        default=16,
        help="Batch size cho AI inference"
    )

    parser.add_argument(
        "--packet-queue-size",
        type=int,
        default=10000,
        help="Kích thước packet queue"
    )

    parser.add_argument(
        "--flow-queue-size",
        type=int,
        default=5000,
        help="Kích thước flow queue"
    )

    parser.add_argument(
        "--flow-timeout",
        type=float,
        default=3.0,
        help="Flow timeout tính bằng giây"
    )

    parser.add_argument(
        "--min-packets",
        type=int,
        default=1,
        help="Số packet tối thiểu để xuất flow"
    )

    args = parser.parse_args()

    run_enterprise_monitor(
        interface_name=args.interface,
        count=args.count,
        workers=args.workers,
        batch_size=args.batch_size,
        packet_queue_size=args.packet_queue_size,
        flow_queue_size=args.flow_queue_size,
        flow_timeout=args.flow_timeout,
        min_packets=args.min_packets
    )


if __name__ == "__main__":
    main()