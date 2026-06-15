"""
Rule-based anomaly detection for sensor values.
"""


NORMAL = "NORMAL"


def check_environment_anomaly(temperature, humidity) -> list[str]:
    """Return anomaly codes for DHT temperature/humidity readings."""
    statuses = []

    if temperature is None:
        statuses.append("TEMP_SENSOR_ERROR")
    elif temperature < -20 or temperature > 60:
        statuses.append("SENSOR_ERROR")

    if humidity is None:
        statuses.append("HUMIDITY_SENSOR_ERROR")
    elif humidity >= 90:
        statuses.append("SANITATION_RISK")
    elif humidity >= 80:
        statuses.append("HIGH_HUMIDITY_WARNING")

    return statuses


def check_distance_anomaly(distance) -> list[str]:
    """Return anomaly codes for ultrasonic distance readings."""
    if distance is None:
        return ["DISTANCE_SENSOR_ERROR"]
    if distance < 0 or distance > 400:
        return ["DISTANCE_SENSOR_ERROR"]
    return []


def get_anomaly_status(temperature=None, humidity=None, distance=None) -> str:
    """Return NORMAL or a pipe-separated list of anomaly status codes."""
    statuses = []
    statuses.extend(check_environment_anomaly(temperature, humidity))
    statuses.extend(check_distance_anomaly(distance))

    if not statuses:
        return NORMAL

    # Preserve order while removing duplicates.
    unique_statuses = list(dict.fromkeys(statuses))
    return "|".join(unique_statuses)
