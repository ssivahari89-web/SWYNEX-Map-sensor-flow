
import pandas as pd

from data_validator import validate_sensor_data
from energy_calculator import calculate_energy


def process_sensor_data():
    input_file = "data/input/practice-data.csv"
    output_file = "data/processed/processed-data.csv"

    print("STARTING ENERGY MONITORING PIPELINE")
    print("-----------------------------------")

    # Step 1: Validate data
    errors = validate_sensor_data(input_file)

    if errors:
        print("Data validation failed:")

        for error in errors:
            print("-", error)

        return

    print("1. Data validation: PASSED")

    # Step 2: Calculate energy
    df = calculate_energy(input_file)

    print("2. Energy calculation: COMPLETED")

    # Step 3: Save processed data
    df.to_csv(output_file, index=False)

    print("3. Processed data saved:", output_file)


if __name__ == "__main__":
    process_sensor_data()
