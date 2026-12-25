# Validation Results

## Project
Energy Monitoring IoT

## Test Environment
- Operating System: macOS
- Language: Python
- Test Framework: unittest

## Test Results

| Test ID | Test Case | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| T01 | Valid sensor data | Accept data | Passed | PASS |
| T02 | Negative watts | Reject invalid data | Error detected | PASS |
| T03 | Invalid voltage | Reject invalid voltage | Error detected | PASS |
| T04 | Missing values | Detect missing values | Error detected | PASS |
| T05 | Empty CSV | Report validation error | Error detected | PASS |
| T06 | Missing columns | Detect missing columns | Error detected | PASS |
| T07 | Invalid sensor ID | Reject invalid sensor ID | Error detected | PASS |
| T08 | Alert output | Generate alert CSV | Output generated | PASS |
| T09 | High power alert | Detect rolling average above 600 W | Alert detected | PASS |

## Summary

- Data validator tests: 7 passed.
- Alert generator tests: 3 passed.
- Total individual tests: 10 passed.

Note: Alert generator tests were executed separately.
