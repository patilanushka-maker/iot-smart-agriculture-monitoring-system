"""Unit tests for the automatic irrigation module."""

import pytest

from smart_agriculture.irrigation import (
    SOIL_MOISTURE_THRESHOLD,
    control_irrigation,
    run_automatic_irrigation,
)

REQUIRED_KEYS = {"soil_moisture", "pump_status", "message"}


def test_soil_moisture_10_turns_pump_on():
    """Soil moisture of 10% should turn the pump ON."""
    result = control_irrigation(10)
    assert result["soil_moisture"] == 10
    assert result["pump_status"] == "ON"


def test_soil_moisture_20_turns_pump_on():
    """Soil moisture of 20% should turn the pump ON."""
    result = control_irrigation(20)
    assert result["soil_moisture"] == 20
    assert result["pump_status"] == "ON"


def test_soil_moisture_29_turns_pump_on():
    """Soil moisture of 29% (just below threshold) should turn the pump ON."""
    result = control_irrigation(29)
    assert result["soil_moisture"] == 29
    assert result["pump_status"] == "ON"


def test_soil_moisture_30_turns_pump_off():
    """Soil moisture of 30% (at threshold) should keep the pump OFF."""
    result = control_irrigation(30)
    assert result["soil_moisture"] == 30
    assert result["pump_status"] == "OFF"


def test_soil_moisture_50_turns_pump_off():
    """Soil moisture of 50% should keep the pump OFF."""
    result = control_irrigation(50)
    assert result["soil_moisture"] == 50
    assert result["pump_status"] == "OFF"


def test_soil_moisture_100_turns_pump_off():
    """Soil moisture of 100% should keep the pump OFF."""
    result = control_irrigation(100)
    assert result["soil_moisture"] == 100
    assert result["pump_status"] == "OFF"


def test_negative_moisture_is_rejected():
    """Negative soil moisture values should raise ValueError."""
    with pytest.raises(ValueError):
        control_irrigation(-5)


def test_moisture_above_100_is_rejected():
    """Soil moisture values above 100 should raise ValueError."""
    with pytest.raises(ValueError):
        control_irrigation(101)


def test_string_input_is_rejected():
    """String soil moisture input should raise TypeError."""
    with pytest.raises(TypeError):
        control_irrigation("25")


def test_none_input_is_rejected():
    """None soil moisture input should raise TypeError."""
    with pytest.raises(TypeError):
        control_irrigation(None)


def test_nan_input_is_rejected():
    """NaN soil moisture input should raise ValueError."""
    with pytest.raises(ValueError):
        control_irrigation(float("nan"))


def test_positive_infinity_input_is_rejected():
    """Positive infinity soil moisture input should raise ValueError."""
    with pytest.raises(ValueError):
        control_irrigation(float("inf"))


def test_negative_infinity_input_is_rejected():
    """Negative infinity soil moisture input should raise ValueError."""
    with pytest.raises(ValueError):
        control_irrigation(float("-inf"))


def test_returned_result_contains_all_required_keys():
    """Verify returned dictionary contains soil_moisture, pump_status, and message."""
    on_result = control_irrigation(20)
    off_result = control_irrigation(45)

    assert isinstance(on_result, dict)
    assert set(on_result.keys()) == REQUIRED_KEYS
    assert isinstance(off_result, dict)
    assert set(off_result.keys()) == REQUIRED_KEYS


def test_sensor_and_irrigation_integration():
    """Verify run_automatic_irrigation integrates sensor readings with irrigation logic."""
    for _ in range(25):
        result = run_automatic_irrigation()
        assert isinstance(result, dict)
        assert set(result.keys()) == REQUIRED_KEYS
        assert 0 <= result["soil_moisture"] <= 100

        if result["soil_moisture"] < SOIL_MOISTURE_THRESHOLD:
            assert result["pump_status"] == "ON"
        else:
            assert result["pump_status"] == "OFF"
