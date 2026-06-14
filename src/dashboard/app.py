import os
import time
import pandas as pd
import streamlit as st
import plotly.express as px
import psutil


LIVE_PACKET_LOG = "results/logs/live_predictions.csv"
ENTERPRISE_LOG = "results/logs/enterprise_events.csv"
SECURITY_ALERT_LOG = "results/logs/security_alerts.csv"
BENCHMARK_FILE = "results/metrics/benchmark_results.csv"


st.set_page_config(
    page_title="Enterprise AI Network Monitoring",
    layout="wide"
)


st.title("Enterprise AI-Based Real-Time Network Monitoring System")
st.caption(
    "Packet Capture → Queue Buffer → Flow Builder → AI Worker Pool → Alert Engine → Dashboard"
)


def load_csv_safely(path):
    if not os.path.exists(path):
        return pd.DataFrame()

    try:
        return pd.read_csv(path)
    except Exception:
        return pd.DataFrame()


def metric_value(value):
    try:
        return f"{value:.2f}"
    except Exception:
        return value


enterprise_df = load_csv_safely(ENTERPRISE_LOG)
alerts_df = load_csv_safely(SECURITY_ALERT_LOG)
benchmark_df = load_csv_safely(BENCHMARK_FILE)
packet_df = load_csv_safely(LIVE_PACKET_LOG)


tab1, tab2, tab3, tab4 = st.tabs([
    "Enterprise Monitoring",
    "Security Alerts",
    "Performance Benchmark",
    "System Resource"
])


with tab1:
    st.header("Enterprise Flow-Based Monitoring")

    if enterprise_df.empty:
        st.warning(
            "Chưa có dữ liệu enterprise_events.csv. "
            "Hãy chạy enterprise_monitor.py trước."
        )
    else:
        total_flows = len(enterprise_df)
        benign_flows = len(enterprise_df[enterprise_df["label"] == "BENIGN"])
        attack_flows = len(enterprise_df[enterprise_df["label"] == "ATTACK"])

        high_alerts = len(enterprise_df[enterprise_df["severity"] == "HIGH"])
        medium_alerts = len(enterprise_df[enterprise_df["severity"] == "MEDIUM"])
        low_alerts = len(enterprise_df[enterprise_df["severity"] == "LOW"])

        avg_latency = enterprise_df["latency_ms"].mean()
        p95_latency = enterprise_df["latency_ms"].quantile(0.95)

        c1, c2, c3, c4, c5 = st.columns(5)

        c1.metric("Total Flows", total_flows)
        c2.metric("BENIGN Flows", benign_flows)
        c3.metric("ATTACK Flows", attack_flows)
        c4.metric("Avg Latency ms", metric_value(avg_latency))
        c5.metric("P95 Latency ms", metric_value(p95_latency))

        c6, c7, c8 = st.columns(3)

        c6.metric("HIGH Alerts", high_alerts)
        c7.metric("MEDIUM Alerts", medium_alerts)
        c8.metric("LOW Alerts", low_alerts)

        st.subheader("Flow Classification Distribution")

        label_count = enterprise_df["label"].value_counts().reset_index()
        label_count.columns = ["label", "count"]

        fig_label = px.pie(
            label_count,
            names="label",
            values="count",
            title="BENIGN vs ATTACK Flows"
        )
        st.plotly_chart(fig_label, use_container_width=True)

        st.subheader("Severity Distribution")

        severity_count = enterprise_df["severity"].value_counts().reset_index()
        severity_count.columns = ["severity", "count"]

        fig_severity = px.bar(
            severity_count,
            x="severity",
            y="count",
            title="Alert Severity Distribution"
        )
        st.plotly_chart(fig_severity, use_container_width=True)

        st.subheader("Protocol Distribution")

        protocol_count = enterprise_df["protocol"].value_counts().reset_index()
        protocol_count.columns = ["protocol", "count"]

        fig_protocol = px.bar(
            protocol_count,
            x="protocol",
            y="count",
            title="Protocol Distribution"
        )
        st.plotly_chart(fig_protocol, use_container_width=True)

        st.subheader("Latency over Flow Index")

        latency_df = enterprise_df.copy()
        latency_df["flow_index"] = range(len(latency_df))

        fig_latency = px.line(
            latency_df,
            x="flow_index",
            y="latency_ms",
            title="AI Inference Latency over Flow Index"
        )
        st.plotly_chart(fig_latency, use_container_width=True)

        st.subheader("Top Source IP")

        top_src = enterprise_df["src_ip"].value_counts().head(10).reset_index()
        top_src.columns = ["src_ip", "count"]

        fig_src = px.bar(
            top_src,
            x="src_ip",
            y="count",
            title="Top Source IP"
        )
        st.plotly_chart(fig_src, use_container_width=True)

        st.subheader("Top Destination Ports")

        top_ports = enterprise_df["dst_port"].value_counts().head(10).reset_index()
        top_ports.columns = ["dst_port", "count"]

        fig_ports = px.bar(
            top_ports,
            x="dst_port",
            y="count",
            title="Top Destination Ports"
        )
        st.plotly_chart(fig_ports, use_container_width=True)

        st.subheader("Latest Enterprise Events")

        st.dataframe(
            enterprise_df.tail(100),
            use_container_width=True
        )


with tab2:
    st.header("Security Alerts")

    if alerts_df.empty:
        st.success(
            "Chưa có cảnh báo tấn công. Điều này bình thường nếu traffic hiện tại là BENIGN."
        )
    else:
        total_alerts = len(alerts_df)
        high = len(alerts_df[alerts_df["severity"] == "HIGH"])
        medium = len(alerts_df[alerts_df["severity"] == "MEDIUM"])
        low = len(alerts_df[alerts_df["severity"] == "LOW"])

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Alerts", total_alerts)
        c2.metric("HIGH", high)
        c3.metric("MEDIUM", medium)
        c4.metric("LOW", low)

        severity_count = alerts_df["severity"].value_counts().reset_index()
        severity_count.columns = ["severity", "count"]

        fig_alert = px.bar(
            severity_count,
            x="severity",
            y="count",
            title="Security Alert Severity"
        )
        st.plotly_chart(fig_alert, use_container_width=True)

        st.subheader("Recent Security Alerts")

        st.dataframe(
            alerts_df.tail(100),
            use_container_width=True
        )


with tab3:
    st.header("Performance Benchmark")

    if benchmark_df.empty:
        st.warning(
            "Chưa có benchmark_results.csv. Hãy chạy benchmark_pipeline.py trước."
        )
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

        batch_df = benchmark_df[
            (benchmark_df["engine"] == "thread")
            & (benchmark_df["workers"] == 4)
        ].copy()

        if not batch_df.empty:
            batch_df = batch_df.sort_values("batch_size")

            st.subheader("Batch Size Effect")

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


with tab4:
    st.header("System Resource")

    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()

    c1, c2, c3 = st.columns(3)

    c1.metric("CPU Usage", f"{cpu_percent}%")
    c2.metric("RAM Usage", f"{memory.percent}%")
    c3.metric("Available RAM GB", f"{memory.available / 1024 / 1024 / 1024:.2f}")

    st.subheader("Data Source Status")

    status_data = pd.DataFrame([
        {
            "file": LIVE_PACKET_LOG,
            "exists": os.path.exists(LIVE_PACKET_LOG),
            "rows": len(packet_df) if not packet_df.empty else 0
        },
        {
            "file": ENTERPRISE_LOG,
            "exists": os.path.exists(ENTERPRISE_LOG),
            "rows": len(enterprise_df) if not enterprise_df.empty else 0
        },
        {
            "file": SECURITY_ALERT_LOG,
            "exists": os.path.exists(SECURITY_ALERT_LOG),
            "rows": len(alerts_df) if not alerts_df.empty else 0
        },
        {
            "file": BENCHMARK_FILE,
            "exists": os.path.exists(BENCHMARK_FILE),
            "rows": len(benchmark_df) if not benchmark_df.empty else 0
        }
    ])

    st.dataframe(status_data, use_container_width=True)

    st.info("Dashboard tự động làm mới sau vài giây để cập nhật dữ liệu realtime.")


time.sleep(3)
st.rerun()