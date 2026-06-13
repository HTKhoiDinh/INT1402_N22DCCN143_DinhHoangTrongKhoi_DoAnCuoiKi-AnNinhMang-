import argparse
import time

from scapy.all import sniff, IP, TCP, UDP, ICMP


def extract_packet_info(packet):
    info = {
        "time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "length": len(packet),
        "src_ip": "",
        "dst_ip": "",
        "protocol": "OTHER",
        "src_port": "",
        "dst_port": "",
        "summary": packet.summary()
    }

    if IP in packet:
        info["src_ip"] = packet[IP].src
        info["dst_ip"] = packet[IP].dst

        if TCP in packet:
            info["protocol"] = "TCP"
            info["src_port"] = packet[TCP].sport
            info["dst_port"] = packet[TCP].dport

        elif UDP in packet:
            info["protocol"] = "UDP"
            info["src_port"] = packet[UDP].sport
            info["dst_port"] = packet[UDP].dport

        elif ICMP in packet:
            info["protocol"] = "ICMP"

        else:
            info["protocol"] = str(packet[IP].proto)

    return info


def handle_packet(packet):
    info = extract_packet_info(packet)

    print(
        f"[PACKET] {info['time']} | "
        f"{info['protocol']} | "
        f"{info['src_ip']}:{info['src_port']} -> "
        f"{info['dst_ip']}:{info['dst_port']} | "
        f"len={info['length']}"
    )


def start_capture(interface_name, count):
    print("========== BẮT ĐẦU CAPTURE PACKET ==========")
    print(f"Interface: {interface_name}")
    print(f"Count    : {count}")
    print("Nhấn Ctrl + C để dừng nếu count = 0")
    print("============================================")

    sniff(
        iface=interface_name,
        prn=handle_packet,
        store=False,
        count=count
    )

    print("\n========== CAPTURE HOÀN TẤT ==========")


def main():
    parser = argparse.ArgumentParser(description="Packet capture trực tiếp từ NIC")

    parser.add_argument(
        "--interface",
        required=True,
        help="Tên interface, ví dụ: Wi-Fi hoặc Ethernet"
    )

    parser.add_argument(
        "--count",
        type=int,
        default=20,
        help="Số packet cần bắt. Đặt 0 để bắt liên tục."
    )

    args = parser.parse_args()

    start_capture(args.interface, args.count)


if __name__ == "__main__":
    main()