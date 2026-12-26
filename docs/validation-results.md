# Validation Results

## Project

Energy Monitoring IoT

## Validation Run

The project test suite is run with:

```bash
python -m pytest -q
```

The tests use temporary CSV files for generated outputs so the checked-in historical datasets and existing live readings are not rewritten.

## Coverage

- Historical data validation, including missing columns, empty input, invalid numeric values, negative power, voltage range, and sensor IDs.
- High-power alerts based on a three-reading rolling average.
- Low-voltage warning and invalid-reading error generation.
- Alert CSV schema consistency, repeat-run idempotence, and preservation of unrelated alert rows.
- Live sensor status, CSV append and duplicate prevention.
- End-to-end live validation, energy calculation, and alert generation.
- Dashboard execution through Streamlit `AppTest`.

## Latest Results

Latest validation: **17 pytest tests passed**. The dashboard rendered in `AppTest` without application exceptions. `py_compile`, the live simulator CLI help, and `git diff --check` also completed successfully.

Alert thresholds are simulation assumptions and are not certified electrical safety limits.
