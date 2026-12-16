"""Automatic irrigation control module for the Smart Agriculture Monitoring System.

Decides whether the simulated water pump should turn ON or OFF based on
soil moisture percentage and a configurable moisture threshold (default 30%),
and integrates with the sensor simulator.
"""

import math

from smart_agriculture.sensor_simulator import generate_sensor_readings

SOIL_MOISTURE_THRESHOLD = 30


def _validate_percentage(value, field_name):
    """Validate that a numeric percentage value is finite and within 0 to 100."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{field_name} must be a number between 0 and 100.")

    if not math.isfinite(value):
        raise ValueError(f"{field_name} must be a finite number between 0 and 100.")

    if value < 0 or value > 100:
        raise ValueError(f"{field_name} must be between 0 and 100.")


def control_irrigation(soil_moisture, threshold=SOIL_MOISTURE_THRESHOLD):
    """Determine pump status based on soil moisture and irrigation threshold.

    Args:
        soil_moisture (int | float): Soil moisture reading from 0 to 100.
        threshold (int | float): Moisture threshold percentage from 0 to 100
            (defaults to SOIL_MOISTURE_THRESHOLD = 30).

    Returns:
        dict: Irrigation decision containing:
            - soil_moisture (int | float): The input soil moisture reading.
            - pump_status (str): "ON" if moisture < threshold, otherwise "OFF".
            - message (str): Human-readable explanation of the decision.

    Raises:
        TypeError: If soil_moisture or threshold is not a number (e.g., str, None, bool).
        ValueError: If soil_moisture or threshold is non-finite (NaN/inf) or outside 0 to 100.
    """
    _validate_percentage(soil_moisture, "soil_moisture")
    _validate_percentage(threshold, "threshold")

    if soil_moisture < threshold:
        pump_status = "ON"
        message = "Soil is dry. Irrigation required."
    else:
        pump_status = "OFF"
        message = "Soil moisture is sufficient. Irrigation not required."

    return {
        "soil_moisture": soil_moisture,
        "pump_status": pump_status,
        "message": message,
    }


def run_automatic_irrigation(threshold=SOIL_MOISTURE_THRESHOLD):
    """Generate simulated sensor readings and evaluate irrigation status.

    Args:
        threshold (int | float): Moisture threshold percentage from 0 to 100
            (defaults to SOIL_MOISTURE_THRESHOLD = 30).

    Returns:
        dict: Result dictionary returned by control_irrigation().
    """
    readings = generate_sensor_readings()
    soil_moisture = readings["soil_moisture"]
    return control_irrigation(soil_moisture, threshold=threshold)
