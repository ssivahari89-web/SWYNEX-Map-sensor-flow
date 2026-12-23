# Project Decision Log

## Decision 1: Python
**Decision:** Python was selected as the primary programming language.

**Reason:** Python provides simple data processing and IoT simulation libraries.

## Decision 2: CSV Data Storage
**Decision:** CSV files are used to store sensor readings.

**Reason:** CSV is lightweight, easy to read, and compatible with Pandas.

## Decision 3: Pandas for Data Validation
**Decision:** Pandas is used to validate and process sensor data.

**Reason:** It provides efficient data handling and missing-value detection.

## Decision 4: Energy Calculation
**Decision:** Energy consumption is calculated using power and elapsed time.

**Formula:**

Energy (kWh) = Power (W) × Time (hours) / 1000

## Decision 5: Streamlit Dashboard
**Decision:** Streamlit is used for dashboard development.

**Reason:** It allows interactive data visualization using Python.

## Decision 6: Simulated Sensor Data
**Decision:** Sensor readings are generated using a Python simulator.

**Reason:** This allows the complete software pipeline to be tested without physical IoT hardware.

## Future Improvements

- Connect physical energy sensors.
- Add real-time monitoring.
- Store readings in a database.
- Add alerts for abnormal power consumption.
