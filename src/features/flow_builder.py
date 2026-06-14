import time
import statistics
from dataclasses import dataclass, field
from typing import Dict, Tuple, List, Optional

from scapy.all import IP, TCP, UDP, ICMP


FlowKey = Tuple[str, str, int, int, int]


def safe_mean(values):
    return statistics.mean(values) if values else 0


def safe_std(values):
    return statistics.stdev(values) if len(values) >= 2 else 0


def safe_var(values):
    return statistics.variance(values) if len(values) >= 2 else 0


def safe_min(values):
    return min(values) if values else 0


def safe_max(values):
    return max(values) if values else 0


def iat_values(timestamps):
    """
    Inter Arrival Time.
    Trả về danh sách khoảng cách thời gian giữa các packet liên tiếp.
    Đơn vị: microseconds.
    """
    if len(timestamps) < 2:
        return []

    timestamps = sorted(timestamps)
    return [
        (timestamps[i] - timestamps[i - 1]) * 1_000_000
        for i in range(1, len(timestamps))
    ]


def extract_packet_basic(packet):
    """
    Trích xuất thông tin cơ bản từ packet Scapy.
    Nếu không phải IP packet thì trả về None.
    """

    if IP not in packet:
        return None

    src_ip = packet[IP].src
    dst_ip = packet[IP].dst
    protocol = int(packet[IP].proto)

    src_port = 0
    dst_port = 0
    tcp_flags = 0
    protocol_name = "OTHER"

    if TCP in packet:
        src_port = int(packet[TCP].sport)
        dst_port = int(packet[TCP].dport)
        tcp_flags = int(packet[TCP].flags)
        protocol_name = "TCP"

    elif UDP in packet:
        src_port = int(packet[UDP].sport)
        dst_port = int(packet[UDP].dport)
        protocol_name = "UDP"

    elif ICMP in packet:
        protocol_name = "ICMP"

    packet_len = len(packet)
    timestamp = time.time()

    return {
        "timestamp": timestamp,
        "src_ip": src_ip,
        "dst_ip": dst_ip,
        "src_port": src_port,
        "dst_port": dst_port,
        "protocol": protocol,
        "protocol_name": protocol_name,
        "packet_length": packet_len,
        "tcp_flags": tcp_flags
    }


@dataclass
class NetworkFlow:
    src_ip: str
    dst_ip: str
    src_port: int
    dst_port: int
    protocol: int
    protocol_name: str

    start_time: float
    last_seen: float

    fwd_lengths: List[int] = field(default_factory=list)
    bwd_lengths: List[int] = field(default_factory=list)

    fwd_timestamps: List[float] = field(default_factory=list)
    bwd_timestamps: List[float] = field(default_factory=list)
    all_timestamps: List[float] = field(default_factory=list)

    fin_count: int = 0
    syn_count: int = 0
    rst_count: int = 0
    psh_count: int = 0
    ack_count: int = 0
    urg_count: int = 0

    packet_count: int = 0

    def add_packet(self, packet_info, direction: str):
        packet_len = packet_info["packet_length"]
        timestamp = packet_info["timestamp"]
        tcp_flags = packet_info["tcp_flags"]

        self.last_seen = timestamp
        self.packet_count += 1
        self.all_timestamps.append(timestamp)

        if direction == "fwd":
            self.fwd_lengths.append(packet_len)
            self.fwd_timestamps.append(timestamp)
        else:
            self.bwd_lengths.append(packet_len)
            self.bwd_timestamps.append(timestamp)

        # TCP flags
        if tcp_flags & 0x01:
            self.fin_count += 1
        if tcp_flags & 0x02:
            self.syn_count += 1
        if tcp_flags & 0x04:
            self.rst_count += 1
        if tcp_flags & 0x08:
            self.psh_count += 1
        if tcp_flags & 0x10:
            self.ack_count += 1
        if tcp_flags & 0x20:
            self.urg_count += 1

    def to_feature_dict(self):
        all_lengths = self.fwd_lengths + self.bwd_lengths

        total_fwd_packets = len(self.fwd_lengths)
        total_bwd_packets = len(self.bwd_lengths)

        total_fwd_bytes = sum(self.fwd_lengths)
        total_bwd_bytes = sum(self.bwd_lengths)
        total_bytes = total_fwd_bytes + total_bwd_bytes
        total_packets = total_fwd_packets + total_bwd_packets

        duration_seconds = max(self.last_seen - self.start_time, 0.000001)
        duration_microseconds = duration_seconds * 1_000_000

        flow_iats = iat_values(self.all_timestamps)
        fwd_iats = iat_values(self.fwd_timestamps)
        bwd_iats = iat_values(self.bwd_timestamps)

        features = {
            "Destination Port": self.dst_port,

            # Protocol có thể không nằm trong realtime_selected_features.json,
            # nhưng để đây cũng không sao. Predictor sẽ tự chọn đúng feature đã train.
            "Protocol": self.protocol,

            "Flow Duration": duration_microseconds,

            "Total Fwd Packets": total_fwd_packets,
            "Total Backward Packets": total_bwd_packets,

            "Total Length of Fwd Packets": total_fwd_bytes,
            "Total Length of Bwd Packets": total_bwd_bytes,

            "Fwd Packet Length Max": safe_max(self.fwd_lengths),
            "Fwd Packet Length Min": safe_min(self.fwd_lengths),
            "Fwd Packet Length Mean": safe_mean(self.fwd_lengths),
            "Fwd Packet Length Std": safe_std(self.fwd_lengths),

            "Bwd Packet Length Max": safe_max(self.bwd_lengths),
            "Bwd Packet Length Min": safe_min(self.bwd_lengths),
            "Bwd Packet Length Mean": safe_mean(self.bwd_lengths),
            "Bwd Packet Length Std": safe_std(self.bwd_lengths),

            "Flow Bytes/s": total_bytes / duration_seconds,
            "Flow Packets/s": total_packets / duration_seconds,

            "Flow IAT Mean": safe_mean(flow_iats),
            "Flow IAT Std": safe_std(flow_iats),
            "Flow IAT Max": safe_max(flow_iats),
            "Flow IAT Min": safe_min(flow_iats),

            "Fwd IAT Total": sum(fwd_iats),
            "Fwd IAT Mean": safe_mean(fwd_iats),
            "Fwd IAT Std": safe_std(fwd_iats),
            "Fwd IAT Max": safe_max(fwd_iats),
            "Fwd IAT Min": safe_min(fwd_iats),

            "Bwd IAT Total": sum(bwd_iats),
            "Bwd IAT Mean": safe_mean(bwd_iats),
            "Bwd IAT Std": safe_std(bwd_iats),
            "Bwd IAT Max": safe_max(bwd_iats),
            "Bwd IAT Min": safe_min(bwd_iats),

            "FIN Flag Count": self.fin_count,
            "SYN Flag Count": self.syn_count,
            "RST Flag Count": self.rst_count,
            "PSH Flag Count": self.psh_count,
            "ACK Flag Count": self.ack_count,
            "URG Flag Count": self.urg_count,

            "Packet Length Min": safe_min(all_lengths),
            "Packet Length Max": safe_max(all_lengths),
            "Packet Length Mean": safe_mean(all_lengths),
            "Packet Length Std": safe_std(all_lengths),
            "Packet Length Variance": safe_var(all_lengths),

            "Average Packet Size": total_bytes / total_packets if total_packets > 0 else 0,
            "Avg Fwd Segment Size": safe_mean(self.fwd_lengths),
            "Avg Bwd Segment Size": safe_mean(self.bwd_lengths),

            "Subflow Fwd Packets": total_fwd_packets,
            "Subflow Fwd Bytes": total_fwd_bytes,
            "Subflow Bwd Packets": total_bwd_packets,
            "Subflow Bwd Bytes": total_bwd_bytes,
        }

        metadata = {
            "src_ip": self.src_ip,
            "dst_ip": self.dst_ip,
            "src_port": self.src_port,
            "dst_port": self.dst_port,
            "protocol": self.protocol_name,
            "start_time": self.start_time,
            "last_seen": self.last_seen,
            "total_packets": total_packets,
            "total_bytes": total_bytes,
            "duration_ms": duration_seconds * 1000
        }

        return features, metadata


class FlowBuilder:
    def __init__(self, flow_timeout=5.0, min_packets=1):
        """
        flow_timeout:
            Nếu flow không có packet mới trong X giây thì xem như flow đã hoàn tất.

        min_packets:
            Số packet tối thiểu để xuất flow.
        """

        self.flow_timeout = flow_timeout
        self.min_packets = min_packets
        self.flows: Dict[FlowKey, NetworkFlow] = {}

    def _make_key(self, packet_info) -> FlowKey:
        return (
            packet_info["src_ip"],
            packet_info["dst_ip"],
            packet_info["src_port"],
            packet_info["dst_port"],
            packet_info["protocol"]
        )

    def _make_reverse_key(self, packet_info) -> FlowKey:
        return (
            packet_info["dst_ip"],
            packet_info["src_ip"],
            packet_info["dst_port"],
            packet_info["src_port"],
            packet_info["protocol"]
        )

    def add_packet(self, packet) -> Optional[dict]:
        """
        Thêm packet vào flow.
        Trả về None vì flow sẽ được xuất bằng flush_expired_flows().
        """

        packet_info = extract_packet_basic(packet)

        if packet_info is None:
            return None

        key = self._make_key(packet_info)
        reverse_key = self._make_reverse_key(packet_info)

        if key in self.flows:
            flow = self.flows[key]
            flow.add_packet(packet_info, direction="fwd")

        elif reverse_key in self.flows:
            flow = self.flows[reverse_key]
            flow.add_packet(packet_info, direction="bwd")

        else:
            flow = NetworkFlow(
                src_ip=packet_info["src_ip"],
                dst_ip=packet_info["dst_ip"],
                src_port=packet_info["src_port"],
                dst_port=packet_info["dst_port"],
                protocol=packet_info["protocol"],
                protocol_name=packet_info["protocol_name"],
                start_time=packet_info["timestamp"],
                last_seen=packet_info["timestamp"]
            )

            flow.add_packet(packet_info, direction="fwd")
            self.flows[key] = flow

        return None

    def flush_expired_flows(self):
        """
        Xuất các flow đã timeout.
        """

        now = time.time()
        expired_keys = []
        completed_flows = []

        for key, flow in self.flows.items():
            idle_time = now - flow.last_seen

            if idle_time >= self.flow_timeout:
                if flow.packet_count >= self.min_packets:
                    features, metadata = flow.to_feature_dict()
                    completed_flows.append({
                        "features": features,
                        "metadata": metadata
                    })

                expired_keys.append(key)

        for key in expired_keys:
            del self.flows[key]

        return completed_flows

    def flush_all(self):
        """
        Xuất toàn bộ flow còn lại, dùng khi chương trình kết thúc.
        """

        completed_flows = []

        for key, flow in self.flows.items():
            if flow.packet_count >= self.min_packets:
                features, metadata = flow.to_feature_dict()
                completed_flows.append({
                    "features": features,
                    "metadata": metadata
                })

        self.flows.clear()

        return completed_flows

    def active_flow_count(self):
        return len(self.flows)