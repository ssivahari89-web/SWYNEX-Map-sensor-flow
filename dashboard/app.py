from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data/processed"
HISTORICAL_FILE = DATA_DIR / "processed-data.csv"
LIVE_FILE = DATA_DIR / "live-readings.csv"
LIVE_PROCESSED_FILE = DATA_DIR / "live-processed-data.csv"
ALERT_FILE = DATA_DIR / "energy-alerts.csv"

READING_COLUMNS = ["timestamp", "sensor_id", "watts", "voltage", "status"]
ALERT_COLUMNS = [
    "timestamp",
    "sensor_id",
    "watts",
    "voltage",
    "status",
    "rolling_avg_watts",
    "alert_type",
    "severity",
    "alert_message",
]

st.set_page_config(
    page_title="Energy Monitor",
    page_icon="⚡",
    layout="wide",
)

st.markdown(
    """
    <style>
    .main { background-color: #0e1117; }
    [data-testid="stMetric"] {
        background-color: #1c2333;
        padding: 16px;
        border-radius: 12px;
    }
    h1 { color: #38bdf8; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("⚡ Energy Monitoring System")
st.caption("IoT Sensor Monitoring | Energy Analytics")


def read_csv_safely(path: Path, required_columns: list[str]) -> pd.DataFrame:
    if not path.exists():
        st.info(f"{path.name} not found. The related dashboard section is unavailable.")
        return pd.DataFrame(columns=required_columns)

    try:
        frame = pd.read_csv(path)
    except pd.errors.EmptyDataError:
        st.warning(f"{path.name} is empty.")
        return pd.DataFrame(columns=required_columns)
    except (OSError, pd.errors.ParserError, UnicodeDecodeError) as error:
        st.error(f"Could not read {path.name}: {error}")
        return pd.DataFrame(columns=required_columns)

    missing_columns = [column for column in required_columns if column not in frame]
    if missing_columns:
        st.error(f"{path.name} is missing columns: {missing_columns}")
        return pd.DataFrame(columns=required_columns)
    if frame.empty:
        st.info(f"{path.name} contains no readings yet.")
        return pd.DataFrame(columns=required_columns)

    frame["timestamp"] = pd.to_datetime(frame["timestamp"], format="mixed", errors="coerce")
    return frame


def _combine_readings(*frames: pd.DataFrame) -> pd.DataFrame:
    nonempty = [frame for frame in frames if not frame.empty]
    if not nonempty:
        return pd.DataFrame(columns=READING_COLUMNS)

    combined = pd.concat(nonempty, ignore_index=True, sort=False)
    combined = combined.drop_duplicates(
        ["timestamp", "sensor_id"], keep="last"
    )
    return combined.sort_values(
        ["timestamp", "sensor_id"], kind="stable", na_position="last"
    )


def _format_value(value, unit: str) -> str:
    if pd.isna(value):
        return "—"
    return f"{float(value):.2f} {unit}"


@st.fragment(run_every="5s")
def render_dashboard() -> None:
    historical_df = read_csv_safely(HISTORICAL_FILE, READING_COLUMNS)
    live_processed_df = read_csv_safely(
        LIVE_PROCESSED_FILE, READING_COLUMNS
    )
    live_df = read_csv_safely(LIVE_FILE, READING_COLUMNS)
    alerts_df = read_csv_safely(ALERT_FILE, ALERT_COLUMNS)

    # Stale sensor detection (15-minute threshold)
    if not live_df.empty:
        current_time = pd.Timestamp.now()
        latest_readings = live_df.groupby("sensor_id")["timestamp"].max()

        for sensor_id, latest_time in latest_readings.items():
            if pd.isna(latest_time):
                st.error(f"STALE SENSOR: {sensor_id} - Invalid timestamp")
                continue

            age_minutes = (
                current_time - latest_time
            ).total_seconds() / 60

            if age_minutes > 15:
                st.error(
                    f"STALE SENSOR: {sensor_id} - "
                    f"No readings for {age_minutes:.1f} minutes."
                )

    history_df = _combine_readings(historical_df, live_processed_df)
    if not live_df.empty:
        processed_keys = set(
            zip(
                history_df.get("timestamp", pd.Series(dtype="datetime64[ns]")),
                history_df.get("sensor_id", pd.Series(dtype=str)).astype(str),
            )
        )
        unprocessed_live = live_df[
            [
                (timestamp, str(sensor_id)) not in processed_keys
                for timestamp, sensor_id in zip(
                    live_df["timestamp"], live_df["sensor_id"]
                )
            ]
        ]
        history_df = _combine_readings(history_df, unprocessed_live)

    sensor_ids = set()
    for frame in (history_df, live_df, alerts_df):
        if not frame.empty:
            sensor_ids.update(frame["sensor_id"].dropna().astype(str))

    if not sensor_ids:
        st.warning("No sensor readings are available yet.")
        st.caption("Start the simulator with `python3 src/live_sensor_simulator.py`.")
        return

    st.sidebar.title("Monitoring Controls")
    st.sidebar.success("Data source: CSV sensor simulation")
    selected_sensor = st.sidebar.selectbox(
        "Select Sensor", sorted(sensor_ids)
    )

    sensor_history = history_df[
        history_df["sensor_id"].astype(str) == selected_sensor
    ].sort_values("timestamp")
    sensor_live = live_df[
        live_df["sensor_id"].astype(str) == selected_sensor
    ].sort_values("timestamp")
    sensor_alerts = alerts_df[
        alerts_df["sensor_id"].astype(str) == selected_sensor
    ].sort_values("timestamp", ascending=False)

    latest = (
        sensor_live.iloc[-1]
        if not sensor_live.empty
        else sensor_history.iloc[-1]
        if not sensor_history.empty
        else None
    )
    high_alert_count = int(
        sensor_alerts["alert_type"].astype(str).str.contains("HIGH_POWER").sum()
    )

    st.subheader("🔴 Live Sensor Monitoring")
    if latest is None:
        st.info("No readings are available for this sensor.")
        current_power = current_voltage = None
        current_status = "UNKNOWN"
    else:
        current_power = latest["watts"]
        current_voltage = latest["voltage"]
        current_status = str(latest["status"])

    metric1, metric2, metric3, metric4 = st.columns(4)
    metric1.metric("Current Power", _format_value(current_power, "W"))
    metric2.metric("Current Voltage", _format_value(current_voltage, "V"))
    metric3.metric("Total Readings", len(sensor_history))
    metric4.metric("High-Power Alerts", high_alert_count)

    if current_status in ("HIGH POWER", "ERROR"):
        st.error(f"Sensor status: {current_status}")
    elif current_status == "LOW VOLTAGE":
        st.warning(f"Sensor status: {current_status}")
    else:
        st.success(f"Sensor status: {current_status}")

    if latest is not None:
        st.caption(f"Latest reading: {latest['timestamp']}")

    if not sensor_live.empty:
        st.subheader("Live Power Consumption")
        st.line_chart(sensor_live.set_index("timestamp")["watts"])
        st.subheader("Live Voltage Monitoring")
        st.line_chart(sensor_live.set_index("timestamp")["voltage"])

    st.divider()
    st.subheader("Historical Data Visualization")
    if sensor_history.empty:
        st.info("Historical or processed readings are not available yet.")
    else:
        st.subheader("Power Consumption History")
        st.line_chart(sensor_history.set_index("timestamp")["watts"])

        st.subheader("Voltage Monitoring History")
        st.line_chart(sensor_history.set_index("timestamp")["voltage"])

        if "energy_kwh" in sensor_history:
            energy = pd.to_numeric(sensor_history["energy_kwh"], errors="coerce")
            if energy.notna().any():
                st.subheader("Energy Consumption")
                st.bar_chart(
                    sensor_history.assign(energy_kwh=energy)
                    .set_index("timestamp")["energy_kwh"]
                )

    st.divider()
    st.subheader("🚨 Alert Monitoring")
    non_normal_alerts = sensor_alerts[
        sensor_alerts["alert_type"].astype(str) != "NORMAL"
    ]
    warning_count = int(
        sensor_alerts["alert_type"].astype(str).str.contains("LOW_VOLTAGE").sum()
    )
    invalid_count = int((sensor_alerts["severity"] == "ERROR").sum())
    alert1, alert2, alert3 = st.columns(3)
    alert1.metric("High Power Alerts", high_alert_count)
    alert2.metric("Low-Voltage Warnings", warning_count)
    alert3.metric("Invalid Readings", invalid_count)

    alert_counts = pd.Series(
        {
            "HIGH_POWER": high_alert_count,
            "LOW_VOLTAGE": warning_count,
            "INVALID_READING": invalid_count,
        },
        name="Count",
    ).to_frame()
    st.subheader("Alert Summary")
    st.bar_chart(alert_counts)

    if not non_normal_alerts.empty:
        st.subheader("Recent Alert History")
        recent_alerts = non_normal_alerts.head(10)
        for _, alert in recent_alerts.iterrows():
            description = (
                f"{alert['timestamp']} · {alert['sensor_id']} · "
                f"{alert['alert_type']}: {alert['alert_message']}"
            )
            if alert["severity"] in ("HIGH", "ERROR"):
                st.error(description)
            else:
                st.warning(description)
        st.dataframe(recent_alerts, width="stretch", hide_index=True)
    else:
        st.success("No active alerts for this sensor.")


render_dashboard()
