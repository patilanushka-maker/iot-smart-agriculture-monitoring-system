"""Unit tests for the sensor_simulator module."""

from smart_agriculture.sensor_simulator import (
    generate_humidity,
    generate_light_intensity,
    generate_sensor_readings,
    generate_soil_moisture,
    generate_temperature,
)

REQUIRED_KEYS = {
    "soil_moisture",
    "temperature",
    "humidity",
    "light_intensity",
}


def test_readings_contain_all_required_parameters():
    """Verify generated readings include all four expected sensor keys."""
    readings = generate_sensor_readings()
    assert isinstance(readings, dict)
    assert set(readings.keys()) == REQUIRED_KEYS


def test_soil_moisture_within_range():
    """Verify soil moisture stays between 0 and 100%."""
    for _ in range(50):
        soil_moisture = generate_soil_moisture()
        assert 0 <= soil_moisture <= 100


def test_temperature_within_range():
    """Verify temperature stays between 10 and 45 °C."""
    for _ in range(50):
        temperature = generate_temperature()
        assert 10 <= temperature <= 45


def test_humidity_within_range():
    """Verify humidity stays between 20 and 100%."""
    for _ in range(50):
        humidity = generate_humidity()
        assert 20 <= humidity <= 100


def test_light_intensity_within_range():
    """Verify light intensity stays between 0 and 1200 lux."""
    for _ in range(50):
        light_intensity = generate_light_intensity()
        assert 0 <= light_intensity <= 1200


def test_readings_are_numeric():
    """Verify every generated sensor reading is an int or float (not bool)."""
    readings = generate_sensor_readings()
    for key, value in readings.items():
        assert isinstance(value, (int, float)) and not isinstance(value, bool), (
            f"Expected numeric value for {key}, got {type(value).__name__}"
        )


def test_multiple_calls_generate_valid_readings():
    """Verify repeated calls consistently produce valid, in-range readings."""
    for _ in range(100):
        readings = generate_sensor_readings()
        assert set(readings.keys()) == REQUIRED_KEYS
        assert 0 <= readings["soil_moisture"] <= 100
        assert 10 <= readings["temperature"] <= 45
        assert 20 <= readings["humidity"] <= 100
        assert 0 <= readings["light_intensity"] <= 1200
        for value in readings.values():
            assert isinstance(value, (int, float)) and not isinstance(value, bool)
