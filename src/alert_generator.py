
import math
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = PROJECT_ROOT / "data/input/practice-data.csv"
OUTPUT_FILE = PROJECT_ROOT / "data/processed/energy-alerts.csv"

ROLLING_WINDOW = 3
HIGH_POWER_LIMIT = 600
LOW_VOLTAGE_LIMIT = 200

OUTPUT_COLUMNS = [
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

REQUIRED_COLUMNS = ["timestamp", "sensor_id", "watts", "voltage"]


def create_alerts(readings: pd.DataFrame) -> pd.DataFrame:
    """Generate alerts for sensor readings."""

    missing_columns = [
        column for column in REQUIRED_COLUMNS if column not in readings
    ]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    alerts = readings.loc[:, REQUIRED_COLUMNS].copy()

    alerts["timestamp"] = pd.to_datetime(
        alerts["timestamp"],
        format="ISO8601",
        errors="coerce"
    )

    alerts["sensor_id"] = alerts["sensor_id"].astype("string").str.strip()
    alerts["watts"] = pd.to_numeric(alerts["watts"], errors="coerce")
    alerts["voltage"] = pd.to_numeric(alerts["voltage"], errors="coerce")

    alerts = alerts.drop_duplicates(
        ["timestamp", "sensor_id"], keep="last"
    )

    alerts = alerts.sort_values(
        ["sensor_id", "timestamp"],
        kind="stable",
        na_position="last"
    ).reset_index(drop=True)

    finite_watts = alerts["watts"].map(
        lambda value: pd.notna(value) and math.isfinite(float(value))
    )

    finite_voltage = alerts["voltage"].map(
        lambda value: pd.notna(value) and math.isfinite(float(value))
    )

    valid_sensor_id = (
        alerts["sensor_id"].str.fullmatch(r"S\d{3}").fillna(False)
    )

    invalid = (
        alerts["timestamp"].isna()
        | ~valid_sensor_id
        | ~finite_watts
        | ~finite_voltage
        | (alerts["watts"] < 0)
        | (alerts["voltage"] < 0)
        | (alerts["voltage"] > 300)
    )

    usable_watts = alerts["watts"].where(~invalid)

    alerts["rolling_avg_watts"] = usable_watts.groupby(
        alerts["sensor_id"], dropna=False
    ).transform(
        lambda values: values.rolling(
            window=ROLLING_WINDOW,
            min_periods=ROLLING_WINDOW
        ).mean()
    )

    high_power = alerts["rolling_avg_watts"] > HIGH_POWER_LIMIT
    low_voltage = alerts["voltage"] < LOW_VOLTAGE_LIMIT

    alert_types = []
    severities = []
    messages = []
    statuses = []

    for is_invalid, is_high, is_low in zip(
        invalid, high_power, low_voltage, strict=True
    ):
        if is_invalid:
            alert_types.append("INVALID_READING")
            severities.append("ERROR")
            messages.append("Missing or invalid sensor reading")
            statuses.append("ERROR")

        else:
            active_alerts = []
            active_messages = []

            if is_high:
                active_alerts.append("HIGH_POWER")
                active_messages.append("Rolling average exceeds 600 W")

            if is_low:
                active_alerts.append("LOW_VOLTAGE")
                active_messages.append("Voltage below 200 V")

            if active_alerts:
                alert_types.append("|".join(active_alerts))
                severities.append("HIGH" if is_high else "WARNING")
                messages.append("; ".join(active_messages))
                statuses.append(
                    "HIGH POWER" if is_high else "LOW VOLTAGE"
                )
            else:
                alert_types.append("NORMAL")
                severities.append("INFO")
                messages.append("No alert")
                statuses.append("NORMAL")

    alerts["status"] = statuses
    alerts["alert_type"] = alert_types
    alerts["severity"] = severities
    alerts["alert_message"] = messages

    return alerts.loc[:, OUTPUT_COLUMNS]


def write_alerts(
    alerts: pd.DataFrame,
    output_file: str | Path = OUTPUT_FILE,
    *,
    append: bool = True,
) -> pd.DataFrame:
    """Save alerts without duplicate or invalid timestamp records."""

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    new_alerts = alerts.reindex(columns=OUTPUT_COLUMNS).copy()

    if append and output_path.exists() and output_path.stat().st_size:

        try:
            existing_alerts = pd.read_csv(output_path)

        except pd.errors.EmptyDataError:
            existing_alerts = pd.DataFrame(columns=OUTPUT_COLUMNS)

        missing_columns = [
            column for column in OUTPUT_COLUMNS
            if column not in existing_alerts
        ]

        if missing_columns:
            raise ValueError(
                f"Existing alert file is missing columns: {missing_columns}"
            )

        combined = pd.concat(
            [
                existing_alerts.loc[:, OUTPUT_COLUMNS],
                new_alerts
            ],
            ignore_index=True
        )

    else:
        combined = new_alerts.copy()

    combined["timestamp"] = pd.to_datetime(
        combined["timestamp"],
        format="ISO8601",
        errors="coerce"
    )

    # Do not save records without valid timestamps or sensor IDs.
    combined = combined.dropna(subset=["timestamp", "sensor_id"])

    combined = combined.drop_duplicates(
        ["timestamp", "sensor_id"],
        keep="last"
    )

    combined = combined.sort_values(
        ["timestamp", "sensor_id"],
        kind="stable"
    )

    combined = combined.loc[:, OUTPUT_COLUMNS]

    combined.to_csv(output_path, index=False)

    return combined


def generate_alerts(
    input_file: str | Path = INPUT_FILE,
    output_file: str | Path = OUTPUT_FILE,
) -> pd.DataFrame:

    readings = pd.read_csv(input_file)

    alerts = create_alerts(readings)

    saved_alerts = write_alerts(
        alerts,
        output_file,
        append=True
    )

    print("ENERGY ALERT REPORT")
    print("-------------------")
    print("Readings processed:", len(alerts))

    high_power_count = alerts["alert_type"].str.contains(
        "HIGH_POWER"
    ).sum()

    low_voltage_count = alerts["alert_type"].str.contains(
        "LOW_VOLTAGE"
    ).sum()

    print("High power alerts:", int(high_power_count))
    print("Low voltage alerts:", int(low_voltage_count))
    print(
        "Invalid readings:",
        int((alerts["severity"] == "ERROR").sum())
    )

    print("Output saved:", output_file)

    return saved_alerts


if __name__ == "__main__":
    generate_alerts()
