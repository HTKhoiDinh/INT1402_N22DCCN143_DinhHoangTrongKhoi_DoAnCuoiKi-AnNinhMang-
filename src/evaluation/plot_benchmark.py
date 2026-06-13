import os
import pandas as pd
import matplotlib.pyplot as plt


INPUT_FILE = "results/metrics/benchmark_results.csv"
OUTPUT_DIR = "results/charts"


def load_benchmark_data():
    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(f"Không tìm thấy file: {INPUT_FILE}")

    df = pd.read_csv(INPUT_FILE)

    df["config"] = (
        df["engine"].astype(str)
        + "_w" + df["workers"].astype(str)
        + "_b" + df["batch_size"].astype(str)
    )

    return df


def plot_throughput(df):
    plt.figure(figsize=(12, 6))
    plt.bar(df["config"], df["throughput_items_per_sec"])
    plt.title("Throughput Comparison")
    plt.xlabel("Configuration")
    plt.ylabel("Throughput items/sec")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    output_path = os.path.join(OUTPUT_DIR, "throughput_comparison.png")
    plt.savefig(output_path, dpi=300)
    plt.close()

    print(f"[OK] Đã lưu: {output_path}")


def plot_avg_latency(df):
    plt.figure(figsize=(12, 6))
    plt.bar(df["config"], df["avg_latency_ms"])
    plt.title("Average Latency Comparison")
    plt.xlabel("Configuration")
    plt.ylabel("Average latency ms")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    output_path = os.path.join(OUTPUT_DIR, "avg_latency_comparison.png")
    plt.savefig(output_path, dpi=300)
    plt.close()

    print(f"[OK] Đã lưu: {output_path}")


def plot_p95_latency(df):
    plt.figure(figsize=(12, 6))
    plt.bar(df["config"], df["p95_latency_ms"])
    plt.title("P95 Latency Comparison")
    plt.xlabel("Configuration")
    plt.ylabel("P95 latency ms")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    output_path = os.path.join(OUTPUT_DIR, "p95_latency_comparison.png")
    plt.savefig(output_path, dpi=300)
    plt.close()

    print(f"[OK] Đã lưu: {output_path}")


def plot_batch_size_effect(df):
    batch_df = df[df["engine"] == "thread"].copy()
    batch_df = batch_df[batch_df["workers"] == 4]
    batch_df = batch_df.sort_values("batch_size")

    plt.figure(figsize=(10, 6))
    plt.plot(
        batch_df["batch_size"],
        batch_df["throughput_items_per_sec"],
        marker="o"
    )
    plt.title("Effect of Batch Size on Throughput")
    plt.xlabel("Batch size")
    plt.ylabel("Throughput items/sec")
    plt.grid(True)
    plt.tight_layout()

    output_path = os.path.join(OUTPUT_DIR, "batch_size_vs_throughput.png")
    plt.savefig(output_path, dpi=300)
    plt.close()

    print(f"[OK] Đã lưu: {output_path}")


def plot_worker_scalability(df):
    scale_df = df[df["batch_size"] == 32].copy()
    scale_df = scale_df[scale_df["engine"].isin(["thread", "process"])]
    scale_df = scale_df.sort_values(["engine", "workers"])

    plt.figure(figsize=(10, 6))

    for engine in scale_df["engine"].unique():
        temp = scale_df[scale_df["engine"] == engine]
        plt.plot(
            temp["workers"],
            temp["throughput_items_per_sec"],
            marker="o",
            label=engine
        )

    plt.title("Scalability by Worker Count")
    plt.xlabel("Number of workers")
    plt.ylabel("Throughput items/sec")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    output_path = os.path.join(OUTPUT_DIR, "worker_scalability.png")
    plt.savefig(output_path, dpi=300)
    plt.close()

    print(f"[OK] Đã lưu: {output_path}")


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("========== VẼ BIỂU ĐỒ BENCHMARK ==========")

    df = load_benchmark_data()

    print("[INFO] Dữ liệu benchmark:")
    print(df[[
        "engine",
        "workers",
        "batch_size",
        "throughput_items_per_sec",
        "avg_latency_ms",
        "p95_latency_ms"
    ]])

    plot_throughput(df)
    plot_avg_latency(df)
    plot_p95_latency(df)
    plot_batch_size_effect(df)
    plot_worker_scalability(df)

    print("\n========== HOÀN TẤT VẼ BIỂU ĐỒ ==========")


if __name__ == "__main__":
    main()