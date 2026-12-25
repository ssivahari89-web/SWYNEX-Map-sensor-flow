
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

st.set_page_config(
    page_title="Energy Monitor",
    page_icon="⚡",
    layout="wide"
)

# Custom styling
st.markdown("""
<style>
.main {
    background-color: #0e1117;
}
[data-testid="stMetric"] {
    background-color: #1c2333;
    padding: 20px;
    border-radius: 12px;
}
h1 {
    color: #38bdf8;
}
</style>
""", unsafe_allow_html=True)

st.title("⚡ Energy Monitoring System")
st.caption("IoT Sensor Monitoring | Energy Analytics")

DATA_FILE = Path("data/processed/processed-data.csv")

if not DATA_FILE.exists():
    st.error("Processed data not found. Run data processor first.")
    st.stop()

df = pd.read_csv(DATA_FILE)
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Sidebar
st.sidebar.title("Monitoring Controls")
st.sidebar.success("Data source: Sensor Simulation")

sensor_ids = df["sensor_id"].unique().tolist()

selected_sensor = st.sidebar.selectbox(
    "Select Sensor",
    sensor_ids
)

filtered_df = df[df["sensor_id"] == selected_sensor]

# Metrics
st.subheader("Energy Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Energy",
    f"{filtered_df['energy_kwh'].sum():.4f} kWh"
)

col2.metric(
    "Average Power",
    f"{filtered_df['watts'].mean():.2f} W"
)

col3.metric(
    "Maximum Power",
    f"{filtered_df['watts'].max():.0f} W"
)

col4.metric(
    "Total Readings",
    len(filtered_df)
)

st.divider()

# Power chart
st.subheader("Power Consumption Trend")

power_chart = filtered_df.set_index("timestamp")["watts"]
st.line_chart(power_chart)

# Energy chart
st.subheader("Energy Consumption")

energy_chart = filtered_df.set_index("timestamp")["energy_kwh"]
st.bar_chart(energy_chart)

# Voltage chart
st.subheader("Voltage Monitoring")

voltage_chart = filtered_df.set_index("timestamp")["voltage"]
st.line_chart(voltage_chart)

# Alert Monitoring
st.divider()
st.subheader("🚨 Alert Monitoring")

ALERT_FILE = Path("data/processed/energy-alerts.csv")

if ALERT_FILE.exists():
    alerts_df = pd.read_csv(ALERT_FILE)
    alerts_df["timestamp"] = pd.to_datetime(alerts_df["timestamp"])

    sensor_alerts = alerts_df[alerts_df["sensor_id"] == selected_sensor]
    high_alerts = sensor_alerts[sensor_alerts["alert_type"].str.contains("HIGH_POWER", na=False)]
    warning_alerts = sensor_alerts[sensor_alerts["severity"] == "WARNING"]
    error_alerts = sensor_alerts[sensor_alerts["severity"] == "ERROR"]

    a1, a2, a3 = st.columns(3)
    a1.metric("High Power Alerts", len(high_alerts))
    a2.metric("Voltage Warnings", len(warning_alerts))
    a3.metric("Invalid Readings", len(error_alerts))

    st.subheader("Alert Details")
    st.dataframe(sensor_alerts[sensor_alerts["alert_type"] != "NORMAL"], width='stretch', hide_index=True)
else:
    st.warning("Alert file not found. Run: python3 src/alert_generator.py")

# Status
st.subheader("Sensor Health")

status_counts = filtered_df["status"].value_counts()

st.bar_chart(status_counts)

# Data table
st.subheader("Detailed Sensor Readings")

st.dataframe(
    filtered_df,
    width='stretch',
    hide_index=True
)

st.success("Monitoring dashboard is running successfully.")
