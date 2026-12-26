# ⚡ Energy Monitoring & IoT

A Python-based Energy Monitoring and IoT Simulation System that generates sensor readings, validates data, calculates energy consumption, detects abnormal conditions, and visualizes real-time energy information through an interactive Streamlit dashboard.

## 🚀 Key Features

- Live sensor data simulation.
- Historical and real-time energy monitoring.
- Automated CSV data validation.
- Energy consumption calculation (kWh).
- Three-reading rolling-average high-power detection.
- Low-voltage and invalid-reading alerts.
- Duplicate alert prevention and CSV upsert handling.
- Interactive Streamlit dashboard.
- Automated testing with Pytest.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Pandas | Data processing |
| Streamlit | Interactive dashboard |
| Matplotlib | Data visualization |
| Pytest | Automated testing |
| CSV | Data storage |

## 📁 Project Structure

```text
Energy_Monitoring_IoT/
├── data/
│   ├── input/
│   └── processed/
├── dashboard/
│   └── app.py
├── docs/
│   ├── architecture.md
│   ├── decision_log.md
│   └── validation-results.md
├── src/
│   ├── alert_generator.py
│   ├── data_processor.py
│   ├── data_validator.py
│   ├── energy_calculator.py
│   ├── live_sensor_simulator.py
│   └── sensor_simulator.py
├── tests/
├── requirements.txt
└── README.md
```

## ⚙️ Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Energy_Monitoring_IoT
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## ▶️ Running the Project

### 1. Generate sensor data

```bash
python3 src/sensor_simulator.py
```

### 2. Validate and process data

```bash
python3 src/data_processor.py
```

### 3. Generate alerts

```bash
python3 src/alert_generator.py
```

### 4. Start live sensor simulation

```bash
python -m src.live_sensor_simulator --interval 5
```

Generate only one reading:

```bash
python -m src.live_sensor_simulator --once
```

### 5. Launch the dashboard

```bash
streamlit run dashboard/app.py
```

Open the local Streamlit URL displayed in Terminal.

## 🚨 Alert Detection Rules

| Condition | Threshold | Severity |
|---|---|---|
| High Power | Three-reading average above 600 W | HIGH |
| Low Voltage | Below 200 V | WARNING |
| Invalid Reading | Invalid sensor data | ERROR |
| Normal | No abnormal condition | INFO |

*Thresholds are simulation values and are not certified electrical safety limits.*

## 📊 Testing & Validation

Automated testing performed using Pytest.

**Latest verification result:**

- Total test cases: 18
- Passed: 18
- Failed: 0

Test coverage includes:
- Data validation.
- Energy calculation and processing.
- High-power rolling-average detection.
- Low-voltage warning generation.
- Invalid sensor reading handling.
- Duplicate alert prevention.
- Live sensor integration.

Run tests:

```bash
python -m pytest -v
```

## 🔮 Future Enhancements

- Physical IoT sensor integration.
- MQTT communication.
- Database integration.
- Configurable alert thresholds.
- Cloud-based monitoring.
- User authentication and reporting.

## 📌 Project Scope

This project is a software-based IoT energy-monitoring simulation. Physical sensor integration and certified electrical safety monitoring are outside its current scope.

---

**Energy Monitoring & IoT | Python | Streamlit | IoT Simulation**