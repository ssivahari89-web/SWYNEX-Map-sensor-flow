# Energy Monitoring IoT – System Architecture

## Project Overview

The project has two CSV-backed paths that share validation, energy calculation, and alert logic:

```text
Historical:
Sensor Simulator (optional) → practice-data.csv
    → Data Validator → Energy Calculator → processed-data.csv
    → Alert Generator → energy-alerts.csv

Live:
Live Sensor Simulator → live-readings.csv
    → Data Validator → Energy Calculator → live-processed-data.csv
    → Rolling Alert Generator → energy-alerts.csv

Streamlit Dashboard ← historical, live, and alert CSV files (refreshes every 5 seconds)
```

The live simulator appends each distinct `(timestamp, sensor_id)` reading. It processes the reading history for per-sensor energy calculations and uses the latest three readings for rolling high-power detection. Alert writes use the same nine-column schema for historical and live readings and upsert on `(timestamp, sensor_id)` to prevent duplicates.

## Components

- **Sensor simulators:** Generate sample historical or continuously appended live CSV readings.
- **Data validator:** Checks required columns, timestamps, sensor IDs, statuses, numeric values, and supported numeric ranges.
- **Data processor:** Validates input, delegates energy calculation, and writes processed records.
- **Energy calculator:** Computes elapsed-time energy in kWh independently for each sensor.
- **Alert generator:** Evaluates rolling power, voltage, and invalid reading conditions; writes the shared alert schema.
- **Dashboard:** Reads the CSV files without generating sensor data and refreshes the displayed metrics and charts every five seconds.

## CSV Schemas

Input readings use `timestamp`, `sensor_id`, `watts`, `voltage`, and `status`. Processed reading files add `time_hours` and `energy_kwh`. Alert rows contain:

`timestamp, sensor_id, watts, voltage, status, rolling_avg_watts, alert_type, severity, alert_message`

## Operational Notes

- Run commands from the repository root; source modules also anchor their default data paths to the project directory.
- `sensor_simulator.py` regenerates historical input and therefore replaces `practice-data.csv`; it is optional.
- The live simulator and dashboard should run in separate terminals.
- This is a software simulation and does not connect to physical hardware.
