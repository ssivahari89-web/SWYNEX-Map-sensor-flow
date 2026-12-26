
import math
from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = [
    "timestamp",
    "sensor_id",
    "watts",
    "voltage",
    "status"
]


def validate_sensor_data(file_path):
    try:
        df = pd.read_csv(file_path)
    except FileNotFoundError:
        return ["Input file not found"]
    except (
        OSError,
        pd.errors.EmptyDataError,
        pd.errors.ParserError
    ) as error:
        return [f"Unable to read CSV: {error}"]

    # 1. Check required columns
    missing_columns = [
        col for col in REQUIRED_COLUMNS if col not in df.columns
    ]

    if missing_columns:
        return [f"Missing columns: {missing_columns}"]

    errors = []

    if df.empty:
        return ["Input file contains no readings"]

    # 2. Check empty values
    if df[REQUIRED_COLUMNS].isnull().any().any():
        errors.append("Missing values detected")

    # 3. Validate timestamps (supports ISO timestamps with and without microseconds)
    timestamps = pd.to_datetime(
        df["timestamp"],
        format="ISO8601",
        errors="coerce"
    )

    if timestamps.isnull().any():
        errors.append("Invalid timestamp values detected")

    # 4. Check numeric values
    watts = pd.to_numeric(df["watts"], errors="coerce")
    voltage = pd.to_numeric(df["voltage"], errors="coerce")

    if watts.isnull().any() or not watts.dropna().map(math.isfinite).all():
        errors.append("Invalid watts values detected")

    if voltage.isnull().any() or not voltage.dropna().map(math.isfinite).all():
        errors.append("Invalid voltage values detected")

    # 5. Check negative watts
    if (watts.dropna() < 0).any():
        errors.append("Negative watts detected")

    # 6. Check voltage range
    if ((voltage.dropna() < 0) | (voltage.dropna() > 300)).any():
        errors.append("Invalid voltage range detected")

    # 7. Check sensor ID
    if not df["sensor_id"].astype(str).str.fullmatch(
        r"S\d{3}"
    ).all():
        errors.append("Invalid sensor ID detected")

    # 8. Check status
    if not df["status"].isin(
        ["NORMAL", "WARNING", "ERROR", "HIGH POWER", "LOW VOLTAGE"]
    ).all():
        errors.append("Invalid sensor status detected")

    return errors


if __name__ == "__main__":
    file_path = (
        Path(__file__).resolve().parents[1]
        / "data/input/practice-data.csv"
    )

    print("Starting sensor data validation...")

    validation_errors = validate_sensor_data(file_path)

    if validation_errors:
        print("\nVALIDATION FAILED")

        for error in validation_errors:
            print("-", error)
    else:
        print("\nVALIDATION PASSED")
