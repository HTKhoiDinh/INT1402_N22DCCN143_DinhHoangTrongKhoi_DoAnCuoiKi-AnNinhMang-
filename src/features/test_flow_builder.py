import argparse
import time

from scapy.all import sniff

from src.features.flow_builder import FlowBuilder


def main():
    parser = argparse.ArgumentParser(description="Test Flow Builder")

    parser.add_argument(
        "--interface",
        required=True,
        help="Interface cần capture"
    )

    parser.add_argument(
        "--count",
        type=int,
        default=100,
        help="Số packet cần bắt"
    )

    parser.add_argument(
        "--timeout",
        type=float,
        default=3.0,
        help="Flow timeout tính bằng giây"
    )

    args = parser.parse_args()

    builder = FlowBuilder(flow_timeout=args.timeout, min_packets=1)

    print("========== TEST FLOW BUILDER ==========")
    print(f"Interface: {args.interface}")
    print(f"Count    : {args.count}")
    print(f"Timeout  : {args.timeout}s")
    print("=======================================")

    def handle_packet(packet):
        builder.add_packet(packet)

        expired_flows = builder.flush_expired_flows()

        for flow in expired_flows:
            meta = flow["metadata"]
            features = flow["features"]

            print(
                f"[FLOW] "
                f"{meta['src_ip']}:{meta['src_port']} -> "
                f"{meta['dst_ip']}:{meta['dst_port']} | "
                f"proto={meta['protocol']} | "
                f"packets={meta['total_packets']} | "
                f"bytes={meta['total_bytes']} | "
                f"duration={meta['duration_ms']:.2f}ms | "
                f"FlowPackets/s={features.get('Flow Packets/s', 0):.2f}"
            )

    sniff(
        iface=args.interface,
        prn=handle_packet,
        store=False,
        count=args.count
    )

    print("\n[INFO] Capture kết thúc, flush toàn bộ flow còn lại...")

    remaining_flows = builder.flush_all()

    for flow in remaining_flows:
        meta = flow["metadata"]
        features = flow["features"]

        print(
            f"[FLOW] "
            f"{meta['src_ip']}:{meta['src_port']} -> "
            f"{meta['dst_ip']}:{meta['dst_port']} | "
            f"proto={meta['protocol']} | "
            f"packets={meta['total_packets']} | "
            f"bytes={meta['total_bytes']} | "
            f"duration={meta['duration_ms']:.2f}ms | "
            f"FlowPackets/s={features.get('Flow Packets/s', 0):.2f}"
        )

    print("\n========== TEST FLOW BUILDER HOÀN TẤT ==========")
    print(f"Tổng flow còn active: {builder.active_flow_count()}")


if __name__ == "__main__":
    main()