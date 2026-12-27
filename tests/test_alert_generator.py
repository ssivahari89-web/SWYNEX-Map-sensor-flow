import pandas as pd

def test_normal_input():
    df = pd.read_csv("data/input/practice-data.csv")
    assert len(df) == 160
    print("T01 NORMAL INPUT: PASS")

def test_alert_output():
    df = pd.read_csv("data/processed/energy-alerts.csv")
    assert len(df) >= 160  # Includes original records and appended live readings
    assert "rolling_avg_watts" in df.columns
    print("T02 ALERT OUTPUT: PASS")

def test_high_power_alert():
    df = pd.read_csv("data/processed/energy-alerts.csv")
    alerts = df[df["alert_type"] == "HIGH_POWER"]
    assert len(alerts) > 0
    assert (alerts["rolling_avg_watts"] > 600).all()
    print("T03 HIGH POWER ALERT: PASS")

if __name__ == "__main__":
    test_normal_input()
    test_alert_output()
    test_high_power_alert()
