import argparse
import subprocess
import sys


def run_command(command):
    print("\n========== RUN COMMAND ==========")
    print(" ".join(command))
    print("=================================\n")

    subprocess.run(command)


def main():
    parser = argparse.ArgumentParser(
        description="AI-Based Real-Time Network Monitoring System"
    )

    parser.add_argument(
        "--mode",
        required=True,
        choices=[
            "preprocess",
            "train",
            "train-realtime",
            "benchmark",
            "plot",
            "list-interfaces",
            "capture",
            "live",
            "enterprise",
            "demo-alerts",
            "dashboard",
        ],
        help="Chế độ chạy hệ thống"
    )

    parser.add_argument(
        "--engine",
        choices=["single", "thread", "process"],
        default="single",
        help="Engine benchmark"
    )

    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="Số worker cho thread/process hoặc live monitor"
    )

    parser.add_argument(
        "--batch-size",
        type=int,
        default=32,
        help="Batch size cho inference"
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=50000,
        help="Số sample dùng cho benchmark"
    )

    parser.add_argument(
        "--interface",
        default="",
        help="Tên interface dùng để capture packet"
    )

    parser.add_argument(
        "--count",
        type=int,
        default=100,
        help="Số packet cần capture/live monitor"
    )

    parser.add_argument(
        "--queue-size",
        type=int,
        default=5000,
        help="Kích thước queue buffer"
    )

    parser.add_argument(
        "--packet-queue-size",
        type=int,
        default=10000,
        help="Kích thước packet queue cho enterprise monitor"
    )

    parser.add_argument(
        "--flow-queue-size",
        type=int,
        default=5000,
        help="Kích thước flow queue cho enterprise monitor"
    )

    parser.add_argument(
        "--flow-timeout",
        type=float,
        default=2.0,
        help="Flow timeout tính bằng giây"
    )

    parser.add_argument(
        "--min-packets",
        type=int,
        default=1,
        help="Số packet tối thiểu để xuất flow"
    )

    args = parser.parse_args()

    if args.mode == "preprocess":
        run_command([
            sys.executable,
            "-m",
            "src.data.preprocess"
        ])

    elif args.mode == "train":
        run_command([
            sys.executable,
            "-m",
            "src.training.train_model"
        ])

    elif args.mode == "train-realtime":
        run_command([
            sys.executable,
            "-m",
            "src.training.train_realtime_model"
        ])

    elif args.mode == "benchmark":
        run_command([
            sys.executable,
            "-m",
            "src.pipeline.benchmark_pipeline",
            "--engine",
            args.engine,
            "--workers",
            str(args.workers),
            "--batch-size",
            str(args.batch_size),
            "--limit",
            str(args.limit)
        ])

    elif args.mode == "plot":
        run_command([
            sys.executable,
            "-m",
            "src.evaluation.plot_benchmark"
        ])

    elif args.mode == "list-interfaces":
        run_command([
            sys.executable,
            "-m",
            "src.capture.list_interfaces"
        ])

    elif args.mode == "capture":
        if not args.interface:
            raise ValueError("Bạn cần truyền --interface để capture packet")

        run_command([
            sys.executable,
            "-m",
            "src.capture.packet_capture",
            "--interface",
            args.interface,
            "--count",
            str(args.count)
        ])

    elif args.mode == "live":
        if not args.interface:
            raise ValueError("Bạn cần truyền --interface để chạy live monitor")

        run_command([
            sys.executable,
            "-m",
            "src.pipeline.live_monitor",
            "--interface",
            args.interface,
            "--count",
            str(args.count),
            "--workers",
            str(args.workers),
            "--batch-size",
            str(args.batch_size),
            "--queue-size",
            str(args.queue_size)
        ])

    elif args.mode == "enterprise":
        if not args.interface:
            raise ValueError("Bạn cần truyền --interface để chạy enterprise monitor")

        run_command([
            sys.executable,
            "-m",
            "src.pipeline.enterprise_monitor",
            "--interface",
            args.interface,
            "--count",
            str(args.count),
            "--workers",
            str(args.workers),
            "--batch-size",
            str(args.batch_size),
            "--packet-queue-size",
            str(args.packet_queue_size),
            "--flow-queue-size",
            str(args.flow_queue_size),
            "--flow-timeout",
            str(args.flow_timeout),
            "--min-packets",
            str(args.min_packets)
        ])

    elif args.mode == "demo-alerts":
        run_command([
            sys.executable,
            "-m",
            "src.testing.generate_demo_alerts"
        ])

    elif args.mode == "dashboard":
        run_command([
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "src/dashboard/app.py"
        ])


if __name__ == "__main__":
    main()