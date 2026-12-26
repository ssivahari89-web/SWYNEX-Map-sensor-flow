
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def generate_sensor_data(total_records=160):
    output_file = PROJECT_ROOT / "data/input/practice-data.csv"
    output_file.parent.mkdir(parents=True, exist_ok=True)

    start_time = datetime.now()

    with output_file.open("w", newline="") as file:
        columns = ["timestamp", "sensor_id", "watts", "voltage", "status"]
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()

        for i in range(total_records):
            watts = random.randint(100, 1000)
            voltage = round(random.uniform(210, 250), 2)
            status = "HIGH POWER" if watts > 600 else "NORMAL"

            writer.writerow({
                "timestamp": (
                    start_time + timedelta(minutes=i)
                ).isoformat(timespec="seconds"),
                "sensor_id": "S001",
                "watts": watts,
                "voltage": voltage,
                "status": status
            })

    print(f"Successfully generated {total_records} readings.")
    print(f"Saved to: {output_file}")


if __name__ == "__main__":
    generate_sensor_data()
