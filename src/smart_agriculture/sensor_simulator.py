"""Sensor simulator module for the Smart Agriculture Monitoring System.

Generates simulated agricultural sensor readings using Python's built-in
random module for soil moisture, temperature, humidity, and light intensity.
"""

import random


def generate_soil_moisture():
    """Return a simulated soil moisture percentage between 0 and 100."""
    return random.randint(0, 100)


def generate_temperature():
    """Return a simulated temperature in degrees Celsius between 10.0 and 45.0."""
    return round(random.uniform(10.0, 45.0), 1)


def generate_humidity():
    """Return a simulated relative humidity percentage between 20 and 100."""
    return random.randint(20, 100)


def generate_light_intensity():
    """Return a simulated light intensity in lux between 0 and 1200."""
    return random.randint(0, 1200)


def generate_sensor_readings():
    """Generate a dictionary containing all four simulated sensor readings.

    Returns:
        dict: Simulated readings with keys:
            - soil_moisture (int): 0 to 100 (%)
            - temperature (float): 10.0 to 45.0 (°C)
            - humidity (int): 20 to 100 (%)
            - light_intensity (int): 0 to 1200 (lux)
    """
    return {
        "soil_moisture": generate_soil_moisture(),
        "temperature": generate_temperature(),
        "humidity": generate_humidity(),
        "light_intensity": generate_light_intensity(),
    }
