import pandas as pd
from pathlib import Path

INPUT_FILE = Path("data/input/practice-data.csv")
OUTPUT_FILE = Path("data/processed/energy-alerts.csv")

ROLLING_WINDOW = 3
HIGH_POWER_LIMIT = 600
LOW_VOLTAGE_LIMIT = 200


def generate_alerts():
    df = pd.read_csv(INPUT_FILE)

    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["watts"] = pd.to_numeric(df["watts"], errors="coerce")
    df["voltage"] = pd.to_numeric(df["voltage"], errors="coerce")

    df = df.sort_values(["sensor_id", "timestamp"]).reset_index(drop=True)

    df["rolling_avg_watts"] = (
        df.groupby("sensor_id")["watts"]
        .transform(lambda values: values.rolling(
            window=ROLLING_WINDOW,
            min_periods=ROLLING_WINDOW
        ).mean())
    )

    df["alert_type"] = "NORMAL"
    df["severity"] = "INFO"
    df["alert_message"] = "No alert"

    high_power = df["rolling_avg_watts"] > HIGH_POWER_LIMIT
    low_voltage = df["voltage"] < LOW_VOLTAGE_LIMIT
    invalid = df["watts"].isna() | df["voltage"].isna()

    df.loc[high_power, "alert_type"] = "HIGH_POWER"
    df.loc[high_power, "severity"] = "HIGH"
    df.loc[high_power, "alert_message"] = "Rolling average exceeds 600 W"

    df.loc[low_voltage, "alert_type"] = df.loc[low_voltage, "alert_type"].apply(
        lambda value: "LOW_VOLTAGE" if value == "NORMAL"
        else value + "|LOW_VOLTAGE"
    )
    df.loc[low_voltage, "severity"] = "WARNING"
    df.loc[low_voltage, "alert_message"] = df.loc[low_voltage, "alert_message"].apply(
        lambda value: "Voltage below 200 V" if value == "No alert"
        else value + "; Voltage below 200 V"
    )

    df.loc[invalid, "alert_type"] = "INVALID_READING"
    df.loc[invalid, "severity"] = "ERROR"
    df.loc[invalid, "alert_message"] = "Missing or invalid numeric reading"

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_FILE, index=False)

    print("ENERGY ALERT REPORT")
    print("-------------------")
    print("Total readings:", len(df))
    print("High power alerts:", int(high_power.sum()))
    print("Low voltage alerts:", int(low_voltage.sum()))
    print("Invalid readings:", int(invalid.sum()))
    print("Output saved:", OUTPUT_FILE)


if __name__ == "__main__":
    generate_alerts()
