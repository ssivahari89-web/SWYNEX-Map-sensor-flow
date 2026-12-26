
import sys
import unittest
import tempfile
from pathlib import Path

import pandas as pd

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "src")
)

from data_validator import validate_sensor_data


class TestDataValidator(unittest.TestCase):

    def create_csv(self, data):
        temp = tempfile.NamedTemporaryFile(
            suffix=".csv", delete=False
        )
        temp.close()

        pd.DataFrame(data).to_csv(temp.name, index=False)

        self.addCleanup(Path(temp.name).unlink, missing_ok=True)
        return temp.name

    def test_valid_data(self):
        data = {
            "timestamp": ["2026-12-23T10:00:00"],
            "sensor_id": ["S001"],
            "watts": [500],
            "voltage": [230],
            "status": ["NORMAL"]
        }
        errors = validate_sensor_data(self.create_csv(data))
        self.assertEqual(errors, [])

    def test_negative_watts(self):
        data = {
            "timestamp": ["2026-12-23T10:00:00"],
            "sensor_id": ["S001"],
            "watts": [-50],
            "voltage": [230],
            "status": ["NORMAL"]
        }
        errors = validate_sensor_data(self.create_csv(data))
        self.assertIn("Negative watts detected", errors)

    def test_invalid_voltage(self):
        data = {
            "timestamp": ["2026-12-23T10:00:00"],
            "sensor_id": ["S001"],
            "watts": [500],
            "voltage": [350],
            "status": ["NORMAL"]
        }
        errors = validate_sensor_data(self.create_csv(data))
        self.assertIn("Invalid voltage range detected", errors)

    def test_missing_values(self):
        data = {
            "timestamp": ["2026-12-23T10:00:00"],
            "sensor_id": ["S001"],
            "watts": [None],
            "voltage": [230],
            "status": ["NORMAL"]
        }
        errors = validate_sensor_data(self.create_csv(data))
        self.assertIn("Missing values detected", errors)

    def test_empty_file(self):
        temp = tempfile.NamedTemporaryFile(
            suffix=".csv", delete=False
        )
        temp.close()
        self.addCleanup(Path(temp.name).unlink, missing_ok=True)

        errors = validate_sensor_data(temp.name)
        self.assertTrue(len(errors) > 0)

    def test_missing_file(self):
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        errors = validate_sensor_data(Path(temp_dir.name) / "missing.csv")
        self.assertIn("Input file not found", errors)

    def test_missing_columns(self):
        data = {
            "timestamp": ["2026-12-23T10:00:00"],
            "sensor_id": ["S001"],
            "watts": [500]
        }
        errors = validate_sensor_data(self.create_csv(data))

        self.assertTrue(
            any("Missing columns" in error for error in errors)
        )

    def test_invalid_sensor_id(self):
        data = {
            "timestamp": ["2026-12-23T10:00:00"],
            "sensor_id": ["INVALID"],
            "watts": [500],
            "voltage": [230],
            "status": ["NORMAL"]
        }
        errors = validate_sensor_data(self.create_csv(data))
        self.assertIn("Invalid sensor ID detected", errors)


if __name__ == "__main__":
    unittest.main(verbosity=2)
