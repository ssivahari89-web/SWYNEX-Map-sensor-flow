# Energy Monitoring IoT – System Architecture

## 1. Project Overview
This project simulates an IoT-based energy monitoring system. It collects simulated sensor readings, validates the data, calculates energy consumption, and displays the results through a Streamlit dashboard.

## 2. System Architecture
Sensor Simulator
↓
CSV Data Storage
↓
Data Validator
↓
Data Processor
↓
Energy Calculator
↓
Processed CSV Storage
↓
Streamlit Dashboard

## 3. Main Components

- **Sensor Simulator:** Generates simulated sensor readings.
- **Data Storage:** Stores raw sensor readings in CSV format.
- **Data Validator:** Checks missing values, invalid readings, voltage limits, and sensor IDs.
- **Data Processor:** Coordinates validation and energy calculation.
- **Energy Calculator:** Calculates energy consumption in kWh.
- **Dashboard:** Displays power, voltage, energy, and sensor status.

## 4. Input Data Fields

| Field | Description |
|---|---|
| timestamp | Reading date and time |
| sensor_id | Sensor identification |
| watts | Power consumption |
| voltage | Voltage reading |
| status | Sensor status |

## 5. Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Streamlit
- CSV

## 6. Project Limitations
This is a software-based sensor simulation. It does not currently collect readings from physical IoT hardware.
