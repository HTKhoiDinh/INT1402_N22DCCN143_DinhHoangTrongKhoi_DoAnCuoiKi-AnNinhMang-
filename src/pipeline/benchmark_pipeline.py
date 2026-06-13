import os
import time
import argparse
import warnings
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

import joblib
import numpy as np
import pandas as pd
import psutil

warnings.filterwarnings("ignore", category=UserWarning)

PROCESSED_DIR = "dataset/processed"
MODEL_PATH = "models/rf_model.pkl"
RESULTS_DIR = "results/metrics"
RESULT_FILE = os.path.join(RESULTS_DIR, "benchmark_results.csv")


_GLOBAL_MODEL = None


def load_test_data(limit=None):
    X_test = np.load(os.path.join(PROCESSED_DIR, "X_test.npy"))

    if limit is not None and limit > 0:
        X_test = X_test[:limit]

    return X_test


def build_batches(X, batch_size):
    batches = []

    for i in range(0, len(X), batch_size):
        batches.append(X[i:i + batch_size])

    return batches


def calculate_metrics(engine, workers, batch_size, total_items, total_time, latencies):
    latencies_ms = np.array(latencies) * 1000

    throughput = total_items / total_time if total_time > 0 else 0

    process = psutil.Process(os.getpid())
    memory_mb = process.memory_info().rss / 1024 / 1024
    cpu_percent = psutil.cpu_percent(interval=0.5)

    metrics = {
        "engine": engine,
        "workers": workers,
        "batch_size": batch_size,
        "total_items": total_items,
        "total_time_sec": total_time,
        "throughput_items_per_sec": throughput,
        "avg_latency_ms": float(np.mean(latencies_ms)),
        "p95_latency_ms": float(np.percentile(latencies_ms, 95)),
        "min_latency_ms": float(np.min(latencies_ms)),
        "max_latency_ms": float(np.max(latencies_ms)),
        "cpu_percent": cpu_percent,
        "memory_mb": memory_mb
    }

    return metrics


def save_metrics(metrics):
    os.makedirs(RESULTS_DIR, exist_ok=True)

    new_df = pd.DataFrame([metrics])

    if os.path.exists(RESULT_FILE):
        old_df = pd.read_csv(RESULT_FILE)
        final_df = pd.concat([old_df, new_df], ignore_index=True)
    else:
        final_df = new_df

    final_df.to_csv(RESULT_FILE, index=False)

    print("\n========== BENCHMARK RESULT ==========")
    for key, value in metrics.items():
        print(f"{key}: {value}")

    print(f"\n[OK] Đã lưu kết quả vào: {RESULT_FILE}")


def benchmark_single(batch_size, limit):
    print("\n========== SINGLE-THREAD BENCHMARK ==========")

    model = joblib.load(MODEL_PATH)

    if hasattr(model, "n_jobs"):
        model.n_jobs = 1

    X = load_test_data(limit)
    batches = build_batches(X, batch_size)

    total_items = 0
    latencies = []

    start_total = time.perf_counter()

    for batch in batches:
        start = time.perf_counter()
        preds = model.predict(batch)
        end = time.perf_counter()

        batch_time = end - start
        per_item_latency = batch_time / len(batch)

        total_items += len(preds)
        latencies.extend([per_item_latency] * len(batch))

    total_time = time.perf_counter() - start_total

    return calculate_metrics(
        engine="single",
        workers=1,
        batch_size=batch_size,
        total_items=total_items,
        total_time=total_time,
        latencies=latencies
    )


def thread_worker(model, batch):
    start = time.perf_counter()
    preds = model.predict(batch)
    end = time.perf_counter()

    batch_time = end - start
    per_item_latency = batch_time / len(batch)

    return len(preds), per_item_latency


def benchmark_thread(workers, batch_size, limit):
    print("\n========== MULTI-THREAD BENCHMARK ==========")

    model = joblib.load(MODEL_PATH)

    if hasattr(model, "n_jobs"):
        model.n_jobs = 1

    X = load_test_data(limit)
    batches = build_batches(X, batch_size)

    total_items = 0
    latencies = []

    start_total = time.perf_counter()

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = []

        for batch in batches:
            futures.append(executor.submit(thread_worker, model, batch))

        for future in futures:
            count, latency = future.result()
            total_items += count
            latencies.extend([latency] * count)

    total_time = time.perf_counter() - start_total

    return calculate_metrics(
        engine="thread",
        workers=workers,
        batch_size=batch_size,
        total_items=total_items,
        total_time=total_time,
        latencies=latencies
    )


def init_process_model():
    global _GLOBAL_MODEL
    _GLOBAL_MODEL = joblib.load(MODEL_PATH)
    
    if hasattr(_GLOBAL_MODEL, "n_jobs"):
        _GLOBAL_MODEL.n_jobs = 1


def process_worker(batch):
    global _GLOBAL_MODEL

    start = time.perf_counter()
    preds = _GLOBAL_MODEL.predict(batch)
    end = time.perf_counter()

    batch_time = end - start
    per_item_latency = batch_time / len(batch)

    return len(preds), per_item_latency


def benchmark_process(workers, batch_size, limit):
    print("\n========== MULTI-PROCESS BENCHMARK ==========")

    X = load_test_data(limit)
    batches = build_batches(X, batch_size)

    total_items = 0
    latencies = []

    start_total = time.perf_counter()

    with ProcessPoolExecutor(
        max_workers=workers,
        initializer=init_process_model
    ) as executor:
        futures = []

        for batch in batches:
            futures.append(executor.submit(process_worker, batch))

        for future in futures:
            count, latency = future.result()
            total_items += count
            latencies.extend([latency] * count)

    total_time = time.perf_counter() - start_total

    return calculate_metrics(
        engine="process",
        workers=workers,
        batch_size=batch_size,
        total_items=total_items,
        total_time=total_time,
        latencies=latencies
    )


def main():
    parser = argparse.ArgumentParser(description="Benchmark AI inference performance")

    parser.add_argument(
        "--engine",
        choices=["single", "thread", "process"],
        required=True,
        help="Kiểu xử lý: single, thread, process"
    )

    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="Số worker cho thread/process"
    )

    parser.add_argument(
        "--batch-size",
        type=int,
        default=32,
        help="Số sample mỗi batch"
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=50000,
        help="Số sample dùng để benchmark"
    )

    args = parser.parse_args()

    print("========== AI INFERENCE BENCHMARK ==========")
    print(f"Engine    : {args.engine}")
    print(f"Workers   : {args.workers}")
    print(f"Batch size: {args.batch_size}")
    print(f"Limit     : {args.limit}")

    if args.engine == "single":
        metrics = benchmark_single(
            batch_size=args.batch_size,
            limit=args.limit
        )

    elif args.engine == "thread":
        metrics = benchmark_thread(
            workers=args.workers,
            batch_size=args.batch_size,
            limit=args.limit
        )

    else:
        metrics = benchmark_process(
            workers=args.workers,
            batch_size=args.batch_size,
            limit=args.limit
        )

    save_metrics(metrics)


if __name__ == "__main__":
    main()