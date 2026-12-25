# ⚡ Energy Monitoring IoT System

## Project Overview
An IoT-based energy monitoring simulation system developed using Python. It generates simulated sensor readings, validates sensor data, calculates energy consumption, and visualizes results through an interactive dashboard.

## Features

- Simulated energy sensor readings.
- Automated sensor data validation.
- Missing and invalid data detection.
- Energy consumption calculation in kWh.
- Power and voltage monitoring.
- Per-sensor rolling average calculation.
- High power, low voltage and invalid reading alerts.
- Interactive Streamlit dashboard.
- Automated unit testing.

## System Architecture
Sensor Simulator → CSV Input → Data Validator → Data Processor → Energy Calculator → Alert Generator → CSV Output → Dashboard

## Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Streamlit
- Unittest
- CSV

## Project Structure

```
Energy_Monitoring_IoT/
├── data/
│   ├── input/
│   └── processed/
├── src/
│   ├── sensor_simulator.py
│   ├── data_validator.py
│   ├── data_processor.py
│   └── energy_calculator.py
├── dashboard/
│   └── app.py
├── tests/
├── docs/
├── requirements.txt
└── README.md
```

## Installation
Clone or download this project.

Create a virtual environment:

```
python3 -m venv .venv
source .venv/bin/activate
```
Install dependencies:

```
pip install -r requirements.txt
```

## Run the Project
Generate sensor data:

```
python3 src/sensor_simulator.py
```
Process sensor data:

```
python3 src/data_processor.py
```
Launch dashboard:

```
streamlit run dashboard/app.py
```
Open `http://localhost:8501` in your browser.

## Run Tests

```
python3 -m unittest discover -s tests -v
```

## Energy Calculation
Energy (kWh) = Power (W) × Time (hours) / 1000

## Testing
The alert generator has 3 standalone tests. The data validator has 7 automated unit tests covering valid data, negative power, invalid voltage, missing values, empty files, missing columns, and invalid sensor IDs.

## Alert Rules

| Rule | Condition | Severity |
|---|---|---|
| High Power | Rolling average above 600 W | HIGH |
| Low Voltage | Voltage below 200 V | WARNING |
| Invalid Reading | Missing or invalid numeric reading | ERROR |

Rolling average uses 3 readings per sensor. Thresholds are simulation assumptions, not certified safety limits.

## Project Scope
This is currently a software-based IoT sensor simulation. Physical sensor integration and real-time hardware monitoring are future improvements.

## Future Enhancements

- Physical sensor integration.
- Real-time energy monitoring.
- Database integration.
- Abnormal energy consumption alerts.

## Author
Developed as an Energy Monitoring IoT simulation project.
