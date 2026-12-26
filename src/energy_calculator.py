
import pandas as pd

REQUIRED_COLUMNS = ["timestamp", "sensor_id", "watts"]


def calculate_energy(file_path):
    df = pd.read_csv(file_path)

    missing_columns = [column for column in REQUIRED_COLUMNS if column not in df]
    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    format="ISO8601",
    errors="coerce"
)
    df["watts"] = pd.to_numeric(df["watts"], errors="coerce")
    if df["timestamp"].isna().any() or df["watts"].isna().any():
        raise ValueError("Cannot calculate energy from invalid timestamps or watts")

    df = df.sort_values(["sensor_id", "timestamp"]).reset_index(drop=True)
    df["time_hours"] = (
        df.groupby("sensor_id")["timestamp"].diff().dt.total_seconds() / 3600
    )

    df["energy_kwh"] = (
        df["watts"] * df["time_hours"] / 1000
    )

    df["energy_kwh"] = df["energy_kwh"].fillna(0)

    total_energy = df["energy_kwh"].sum()

    print("ENERGY CALCULATION REPORT")
    print("------------------------")
    print("Total readings:", len(df))
    print("Total energy:", round(total_energy, 4), "kWh")
    print("Average power:", round(df["watts"].mean(), 2), "W")
    print("Maximum power:", df["watts"].max(), "W")
    print("Minimum power:", df["watts"].min(), "W")

    return df


if __name__ == "__main__":
    calculate_energy("data/input/practice-data.csv")
