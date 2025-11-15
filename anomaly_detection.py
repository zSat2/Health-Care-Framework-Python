# anomaly_detection.py

def is_anomalous(data):
    """
    Returns True if the given sensor data dict has values outside safe ranges.
    Safe ranges (example):
      - heart_rate: 50–100 bpm
      - temperature: 20.0–30.0 °C
    """
    hr = data.get("heart_rate", 0)  # Default to 0 if not found
    temp = data.get("temperature", 0.0)

    # Debugging: print temperature and heart rate
    print(f"Debug: Heart rate: {hr}, Temperature: {temp}")

    if hr < 50 or hr > 100:
        return True
    if temp < 20.0 or temp > 30.0:  # Updated to 20-30 °C range
        return True
    return False
