
import pandas as pd


def calculate_energy(file_path):
    df = pd.read_csv(file_path)

    # Convert timestamp into datetime
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    # Sort readings by timestamp
    df = df.sort_values("timestamp").reset_index(drop=True)

    # Calculate time difference in hours
    df["time_hours"] = (
        df["timestamp"].diff().dt.total_seconds() / 3600
    )

    # Calculate energy in kWh
    df["energy_kwh"] = (
        df["watts"] * df["time_hours"] / 1000
    )

    # First reading has no previous interval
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
