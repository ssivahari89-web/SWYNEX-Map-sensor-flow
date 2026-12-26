import csv
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from src.alert_generator import (
    OUTPUT_COLUMNS,
    create_alerts,
    generate_alerts,
    write_alerts,
)
from src import live_sensor_simulator


class TestAlertGeneration(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.root = Path(self.temp_dir.name)

    @staticmethod
    def make_readings(watts, voltages=None):
        voltages = voltages or [230] * len(watts)
        return pd.DataFrame({
            "timestamp": [
                f"2026-12-25T10:00:{index:02d}" for index in range(len(watts))
            ],
            "sensor_id": ["S001"] * len(watts),
            "watts": watts,
            "voltage": voltages,
            "status": ["NORMAL"] * len(watts),
        })

    def test_high_power_uses_three_reading_rolling_average(self):
        alerts = create_alerts(self.make_readings([700, 650, 700]))

        self.assertEqual(alerts.iloc[0]["alert_type"], "NORMAL")
        self.assertEqual(alerts.iloc[1]["alert_type"], "NORMAL")
        self.assertEqual(alerts.iloc[-1]["alert_type"], "HIGH_POWER")
        self.assertEqual(alerts.iloc[-1]["severity"], "HIGH")
        self.assertGreater(alerts.iloc[-1]["rolling_avg_watts"], 600)

    def test_low_voltage_generates_warning(self):
        alerts = create_alerts(self.make_readings([350], [195]))

        self.assertEqual(alerts.iloc[0]["alert_type"], "LOW_VOLTAGE")
        self.assertEqual(alerts.iloc[0]["severity"], "WARNING")
        self.assertEqual(alerts.iloc[0]["status"], "LOW VOLTAGE")

    def test_invalid_reading_generates_error(self):
        readings = self.make_readings(["not-a-number"])
        alerts = create_alerts(readings)

        self.assertEqual(alerts.iloc[0]["alert_type"], "INVALID_READING")
        self.assertEqual(alerts.iloc[0]["severity"], "ERROR")
        self.assertEqual(alerts.iloc[0]["status"], "ERROR")

    def test_alert_csv_upserts_without_duplicate_records(self):
        input_file = self.root / "readings.csv"
        output_file = self.root / "alerts.csv"
        self.make_readings([700, 650, 700]).to_csv(input_file, index=False)
        preserved_alert = create_alerts(self.make_readings([400])).copy()
        preserved_alert["timestamp"] = pd.Timestamp("2026-12-24T10:00:00")
        preserved_alert["sensor_id"] = "S002"
        write_alerts(preserved_alert, output_file, append=False)

        generate_alerts(input_file, output_file)
        generate_alerts(input_file, output_file)
        saved = pd.read_csv(output_file)

        self.assertEqual(list(saved.columns), OUTPUT_COLUMNS)
        self.assertEqual(len(saved), 4)
        self.assertEqual(saved.iloc[-1]["alert_type"], "HIGH_POWER")
        self.assertIn("S002", saved["sensor_id"].values)


class TestLiveSensorIntegration(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.root = Path(self.temp_dir.name)
        self.live_file = self.root / "live-readings.csv"
        self.processed_file = self.root / "live-processed-data.csv"
        self.alert_file = self.root / "energy-alerts.csv"

    def test_live_reading_flows_through_processing_and_alerts(self):
        moments = iter([
            datetime(2026, 12, 25, 10, 0, second)
            for second in (0, 1, 2)
        ])

        class FixedDateTime:
            @staticmethod
            def now():
                return next(moments)

        with (
            patch.object(live_sensor_simulator, "datetime", FixedDateTime),
            patch.object(live_sensor_simulator.random, "randint", return_value=700),
            patch.object(live_sensor_simulator.random, "uniform", return_value=230),
        ):
            for _ in range(3):
                live_sensor_simulator.generate_live_reading(
                    self.live_file, self.processed_file, self.alert_file
                )

        live = pd.read_csv(self.live_file)
        processed = pd.read_csv(self.processed_file)
        alerts = pd.read_csv(self.alert_file)
        self.assertEqual(len(live), 3)
        self.assertTrue((live["status"] == "HIGH POWER").all())
        self.assertEqual(len(processed), 3)
        self.assertIn("energy_kwh", processed)
        self.assertEqual(list(alerts.columns), OUTPUT_COLUMNS)
        self.assertEqual(len(alerts), 3)
        self.assertEqual(alerts.iloc[-1]["alert_type"], "HIGH_POWER")
        self.assertEqual(alerts.iloc[-1]["severity"], "HIGH")

    def test_low_voltage_live_reading_is_warned(self):
        with (
            patch.object(live_sensor_simulator.random, "randint", return_value=500),
            patch.object(live_sensor_simulator.random, "uniform", return_value=195),
        ):
            reading = live_sensor_simulator.generate_live_reading(
                self.live_file, self.processed_file, self.alert_file
            )

        alert = pd.read_csv(self.alert_file).iloc[0]
        self.assertEqual(reading["status"], "LOW VOLTAGE")
        self.assertEqual(alert["alert_type"], "LOW_VOLTAGE")
        self.assertEqual(alert["severity"], "WARNING")

    def test_duplicate_timestamp_and_sensor_is_not_appended(self):
        fixed_time = datetime(2026, 12, 25, 10, 0)

        class FixedDateTime:
            @staticmethod
            def now():
                return fixed_time

        with (
            patch.object(live_sensor_simulator, "datetime", FixedDateTime),
            patch.object(live_sensor_simulator.random, "randint", return_value=500),
            patch.object(live_sensor_simulator.random, "uniform", return_value=230),
        ):
            for _ in range(2):
                live_sensor_simulator.generate_live_reading(
                    self.live_file, self.processed_file, self.alert_file
                )

        with self.live_file.open(newline="") as file:
            self.assertEqual(sum(1 for _ in csv.DictReader(file)), 1)
        self.assertEqual(len(pd.read_csv(self.alert_file)), 1)
        self.assertEqual(len(pd.read_csv(self.processed_file)), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
