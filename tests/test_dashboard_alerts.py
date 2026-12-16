"""Automated tests for Phase 7A: Low Moisture Alert in the Streamlit dashboard."""

from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from smart_agriculture.app import get_moisture_alert
from smart_agriculture.irrigation import control_irrigation

APP_PATH = Path(__file__).resolve().parents[1] / "src" / "smart_agriculture" / "app.py"


def _mock_history(soil_moisture, pump_status):
    """Return a single-record sensor history list for AppTest scenarios."""
    return [
        {
            "timestamp": "2026-12-16T12:00:00",
            "soil_moisture": soil_moisture,
            "temperature": 28.5,
            "humidity": 60,
            "light_intensity": 700,
            "pump_status": pump_status,
        }
    ]


def test_alert_below_threshold_shows_warning_and_matches_pump_on():
    """Soil moisture below 30% should produce a warning alert matching Pump ON."""
    for moisture in (10, 20, 29):
        irrigation_result = control_irrigation(moisture)
        alert = get_moisture_alert(irrigation_result)

        assert irrigation_result["pump_status"] == "ON"
        assert alert["level"] == "warning"
        assert "LOW MOISTURE ALERT" in alert["message"]
        assert "Pump is ON" in alert["message"]
        assert "Irrigation required" in alert["message"]


def test_alert_at_threshold_30_shows_success_and_matches_pump_off():
    """Soil moisture exactly at 30% should produce a success alert matching Pump OFF."""
    irrigation_result = control_irrigation(30)
    alert = get_moisture_alert(irrigation_result)

    assert irrigation_result["pump_status"] == "OFF"
    assert alert["level"] == "success"
    assert "Soil Moisture Optimal" in alert["message"]
    assert "Pump is OFF" in alert["message"]
    assert "Irrigation not required" in alert["message"]


def test_alert_above_threshold_shows_success_and_matches_pump_off():
    """Soil moisture above 30% should produce a success alert matching Pump OFF."""
    for moisture in (31, 55, 100):
        irrigation_result = control_irrigation(moisture)
        alert = get_moisture_alert(irrigation_result)

        assert irrigation_result["pump_status"] == "OFF"
        assert alert["level"] == "success"
        assert "Soil Moisture Optimal" in alert["message"]
        assert "Pump is OFF" in alert["message"]
        assert "Irrigation not required" in alert["message"]


def test_alert_handles_missing_sensor_history_safely():
    """None irrigation result should produce a safe informational message."""
    alert = get_moisture_alert(None)
    assert alert["level"] == "info"
    assert "No sensor data available" in alert["message"]


def test_dashboard_apptest_low_moisture_warning():
    """Streamlit dashboard renders a prominent warning when moisture is below 30%."""
    with patch(
        "smart_agriculture.data_manager.get_sensor_history",
        return_value=_mock_history(20, "ON"),
    ):
        at = AppTest.from_file(str(APP_PATH))
        at.run(timeout=15)

        assert not at.exception
        warning_texts = [w.value for w in at.warning]
        assert any("LOW MOISTURE ALERT" in text and "20%" in text for text in warning_texts)
        assert any("Pump is ON" in text for text in warning_texts)


def test_dashboard_apptest_threshold_30_success():
    """Streamlit dashboard renders a success banner when moisture is exactly 30%."""
    with patch(
        "smart_agriculture.data_manager.get_sensor_history",
        return_value=_mock_history(30, "OFF"),
    ):
        at = AppTest.from_file(str(APP_PATH))
        at.run(timeout=15)

        assert not at.exception
        success_texts = [s.value for s in at.success]
        assert any("Soil Moisture Optimal" in text and "30%" in text for text in success_texts)
        assert any("Pump is OFF" in text for text in success_texts)
        assert len(at.warning) == 0


def test_dashboard_apptest_above_threshold_success():
    """Streamlit dashboard renders a success banner when moisture is above 30%."""
    with patch(
        "smart_agriculture.data_manager.get_sensor_history",
        return_value=_mock_history(65, "OFF"),
    ):
        at = AppTest.from_file(str(APP_PATH))
        at.run(timeout=15)

        assert not at.exception
        success_texts = [s.value for s in at.success]
        assert any("Soil Moisture Optimal" in text and "65%" in text for text in success_texts)
        assert any("Pump is OFF" in text for text in success_texts)
        assert len(at.warning) == 0


def test_dashboard_apptest_missing_history_safe():
    """Streamlit dashboard handles empty/missing history safely without warnings or errors."""
    with patch("smart_agriculture.data_manager.get_sensor_history", return_value=[]):
        at = AppTest.from_file(str(APP_PATH))
        at.run(timeout=15)

        assert not at.exception
        assert len(at.warning) == 0
        assert len(at.success) == 0
        info_texts = [i.value for i in at.info]
        assert any("No sensor data available" in text for text in info_texts)
