
import argparse
import csv
import random
import time
from datetime import datetime
from pathlib import Path

import pandas as pd

if __package__:
    from .alert_generator import create_alerts, write_alerts
    from .data_processor import process_sensor_data
else:
    from alert_generator import create_alerts, write_alerts
    from data_processor import process_sensor_data

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_FILE = PROJECT_ROOT / "data/processed/live-readings.csv"
PROCESSED_FILE = PROJECT_ROOT / "data/processed/live-processed-data.csv"
ALERT_FILE = PROJECT_ROOT / "data/processed/energy-alerts.csv"

READING_COLUMNS = ["timestamp", "sensor_id", "watts", "voltage", "status"]


def _append_reading_if_new(output_file: Path, reading: dict) -> bool:
    output_file.parent.mkdir(parents=True, exist_ok=True)
    has_content = output_file.exists() and output_file.stat().st_size > 0

    if has_content:
        with output_file.open(newline="") as existing_file:
            reader = csv.DictReader(existing_file)

            if reader.fieldnames != READING_COLUMNS:
                raise ValueError(
                    f"{output_file} must have columns {READING_COLUMNS}"
                )

            for existing in reader:
                if (
                    existing["timestamp"] == reading["timestamp"]
                    and existing["sensor_id"] == reading["sensor_id"]
                ):
                    return False

    with output_file.open("a", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=READING_COLUMNS)

        if not has_content:
            writer.writeheader()

        writer.writerow(reading)

    return True


def generate_live_reading(
    output_file: str | Path = OUTPUT_FILE,
    processed_file: str | Path = PROCESSED_FILE,
    alert_file: str | Path = ALERT_FILE,
) -> dict:

    output_path = Path(output_file)

    reading = {
        "timestamp": datetime.now().isoformat(timespec="microseconds"),
        "sensor_id": "S001",
        "watts": random.randint(100, 1000),
        "voltage": round(random.uniform(190, 250), 2),
    }

    watts = reading["watts"]
    voltage = reading["voltage"]

    reading["status"] = (
        "HIGH POWER" if watts > 600
        else "LOW VOLTAGE" if voltage < 200
        else "NORMAL"
    )

    if not _append_reading_if_new(output_path, reading):
        return reading

    # Process live sensor data
    process_sensor_data(output_path, processed_file)

    # Read live readings
    live_readings = pd.read_csv(output_path)

    # Parse ISO timestamps correctly
    live_readings["timestamp"] = pd.to_datetime(
        live_readings["timestamp"],
        format="ISO8601",
        errors="coerce"
    )

    # Select latest three readings per sensor
    recent_readings = (
        live_readings.sort_values(
            ["sensor_id", "timestamp"], kind="stable"
        )
        .groupby("sensor_id", dropna=False, group_keys=False)
        .tail(3)
    )

    # Generate alerts
    latest_alerts = create_alerts(recent_readings)

    latest_alerts = (
        latest_alerts.sort_values(
            ["sensor_id", "timestamp"], kind="stable"
        )
        .groupby("sensor_id", dropna=False, group_keys=False)
        .tail(1)
    )

    # Save alerts
    write_alerts(latest_alerts, alert_file, append=True)

    return reading


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate live sensor readings."
    )

    parser.add_argument(
        "--interval",
        type=float,
        default=5.0,
        help="Seconds between readings (default: 5)",
    )

    parser.add_argument(
        "--once",
        action="store_true",
        help="Generate one reading and exit",
    )

    args = parser.parse_args()

    if args.interval <= 0:
        parser.error("--interval must be greater than zero")

    while True:
        reading = generate_live_reading()
        print(reading, flush=True)

        if args.once:
            return

        time.sleep(args.interval)


if __name__ == "__main__":
    main()
