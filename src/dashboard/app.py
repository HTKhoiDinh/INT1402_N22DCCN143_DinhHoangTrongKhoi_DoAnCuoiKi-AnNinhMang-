import os
import time
import pandas as pd
import streamlit as st
import plotly.express as px
import psutil


LIVE_LOG_FILE = "results/logs/live_predictions.csv"
BENCHMARK_FILE = "results/metrics/benchmark_results.csv"


st.set_page_config(
    page_title="AI Network Monitoring Dashboard",
    layout="wide"
)


st.title("AI-Based Real-Time Network Monitoring System")
st.caption("Realtime Packet Capture + Producer-Consumer + AI Inference + Performance Benchmark")


def load_live_data():
    if not os.path.exists(LIVE_LOG_FILE):
        return pd.DataFrame()

    try:
        return pd.read_csv(LIVE_LOG_FILE)
    except Exception:
        return pd.DataFrame()


def load_benchmark_data():
    if not os.path.exists(BENCHMARK_FILE):
        return pd.DataFrame()

    try:
        return pd.read_csv(BENCHMARK_FILE)
    except Exception:
        return pd.DataFrame()


tab1, tab2, tab3 = st.tabs([
    "Realtime Monitoring",
    "Performance Benchmark",
    "System Resource"
])


with tab1:
    st.header("Realtime Monitoring")

    live_df = load_live_data()

    if live_df.empty:
        st.warning("Chưa có dữ liệu realtime. Hãy chạy live_monitor.py trước.")
    else:
        total_packets = len(live_df)
        benign_count = len(live_df[live_df["label"] == "BENIGN"])
        attack_count = len(live_df[live_df["label"] == "ATTACK"])
        avg_latency = live_df["latency_ms"].mean()
        p95_latency = live_df["latency_ms"].quantile(0.95)

        c1, c2, c3, c4, c5 = st.columns(5)

        c1.metric("Total Packets", total_packets)
        c2.metric("BENIGN", benign_count)
        c3.metric("ATTACK", attack_count)
        c4.metric("Avg Latency ms", f"{avg_latency:.2f}")
        c5.metric("P95 Latency ms", f"{p95_latency:.2f}")

        st.subheader("Prediction Distribution")

        label_count = live_df["label"].value_counts().reset_index()
        label_count.columns = ["label", "count"]

        fig_label = px.pie(
            label_count,
            names="label",
            values="count",
            title="BENIGN vs ATTACK"
        )
        st.plotly_chart(fig_label, use_container_width=True)

        st.subheader("Protocol Distribution")

        protocol_count = live_df["protocol"].value_counts().reset_index()
        protocol_count.columns = ["protocol", "count"]

        fig_protocol = px.bar(
            protocol_count,
            x="protocol",
            y="count",
            title="Captured Protocols"
        )
        st.plotly_chart(fig_protocol, use_container_width=True)

        st.subheader("Latency over Time")

        latency_df = live_df.copy()
        latency_df["index"] = range(len(latency_df))

        fig_latency = px.line(
            latency_df,
            x="index",
            y="latency_ms",
            title="Realtime Inference Latency"
        )
        st.plotly_chart(fig_latency, use_container_width=True)

        st.subheader("Latest Packets")

        st.dataframe(
            live_df.tail(100),
            use_container_width=True
        )


with tab2:
    st.header("Performance Benchmark")

    benchmark_df = load_benchmark_data()

    if benchmark_df.empty:
        st.warning("Chưa có dữ liệu benchmark. Hãy chạy benchmark_pipeline.py trước.")
    else:
        benchmark_df["config"] = (
            benchmark_df["engine"].astype(str)
            + "_w" + benchmark_df["workers"].astype(str)
            + "_b" + benchmark_df["batch_size"].astype(str)
        )

        st.subheader("Benchmark Table")
        st.dataframe(benchmark_df, use_container_width=True)

        st.subheader("Throughput Comparison")

        fig_throughput = px.bar(
            benchmark_df,
            x="config",
            y="throughput_items_per_sec",
            title="Throughput Comparison",
            labels={
                "config": "Configuration",
                "throughput_items_per_sec": "Throughput items/sec"
            }
        )
        st.plotly_chart(fig_throughput, use_container_width=True)

        st.subheader("Average Latency Comparison")

        fig_avg_latency = px.bar(
            benchmark_df,
            x="config",
            y="avg_latency_ms",
            title="Average Latency Comparison",
            labels={
                "config": "Configuration",
                "avg_latency_ms": "Average latency ms"
            }
        )
        st.plotly_chart(fig_avg_latency, use_container_width=True)

        st.subheader("P95 Latency Comparison")

        fig_p95_latency = px.bar(
            benchmark_df,
            x="config",
            y="p95_latency_ms",
            title="P95 Latency Comparison",
            labels={
                "config": "Configuration",
                "p95_latency_ms": "P95 latency ms"
            }
        )
        st.plotly_chart(fig_p95_latency, use_container_width=True)

        st.subheader("Batch Size Effect")

        batch_df = benchmark_df[
            (benchmark_df["engine"] == "thread") &
            (benchmark_df["workers"] == 4)
        ].copy()

        if not batch_df.empty:
            batch_df = batch_df.sort_values("batch_size")

            fig_batch = px.line(
                batch_df,
                x="batch_size",
                y="throughput_items_per_sec",
                markers=True,
                title="Effect of Batch Size on Throughput",
                labels={
                    "batch_size": "Batch size",
                    "throughput_items_per_sec": "Throughput items/sec"
                }
            )
            st.plotly_chart(fig_batch, use_container_width=True)


with tab3:
    st.header("System Resource")

    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()

    c1, c2, c3 = st.columns(3)

    c1.metric("CPU Usage", f"{cpu_percent}%")
    c2.metric("RAM Usage", f"{memory.percent}%")
    c3.metric("Available RAM GB", f"{memory.available / 1024 / 1024 / 1024:.2f}")

    st.info("Dashboard tự làm mới sau vài giây để cập nhật log realtime.")

time.sleep(3)
st.rerun()