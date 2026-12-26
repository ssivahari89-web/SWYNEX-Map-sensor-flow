from pathlib import Path

if __package__:
    from .data_validator import validate_sensor_data
    from .energy_calculator import calculate_energy
else:
    from data_validator import validate_sensor_data
    from energy_calculator import calculate_energy

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = PROJECT_ROOT / "data/input/practice-data.csv"
OUTPUT_FILE = PROJECT_ROOT / "data/processed/processed-data.csv"


def process_sensor_data(input_file=INPUT_FILE, output_file=OUTPUT_FILE):
    print("STARTING ENERGY MONITORING PIPELINE")
    print("-----------------------------------")

    errors = validate_sensor_data(input_file)
    if errors:
        print("Data validation failed:")
        for error in errors:
            print("-", error)
        return None

    print("1. Data validation: PASSED")
    df = calculate_energy(input_file)
    print("2. Energy calculation: COMPLETED")

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    print("3. Processed data saved:", output_path)
    return df


if __name__ == "__main__":
    process_sensor_data()
