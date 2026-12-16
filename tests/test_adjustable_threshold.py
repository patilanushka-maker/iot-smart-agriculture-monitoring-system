"""Automated tests for Phase 7C: Adjustable Irrigation Threshold."""

from pathlib import Path
from unittest.mock import patch

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from smart_agriculture.app import create_sensor_chart, get_moisture_alert
from smart_agriculture.irrigation import (
    SOIL_MOISTURE_THRESHOLD,
    control_irrigation,
    run_automatic_irrigation,
)

APP_PATH = Path(__file__).resolve().parents[1] / "src" / "smart_agriculture" / "app.py"


def _mock_history(soil_moisture=40, pump_status="OFF"):
    """Return a single-record sensor history list for dashboard slider tests."""
    return [
        {
            "timestamp": "2026-12-16T12:15:00",
            "soil_moisture": soil_moisture,
            "temperature": 28.0,
            "humidity": 62,
            "light_intensity": 680,
            "pump_status": pump_status,
        }
    ]


def test_default_threshold_remains_30():
    """Verify default threshold stays 30% when threshold argument is omitted."""
    assert SOIL_MOISTURE_THRESHOLD == 30
    assert control_irrigation(29)["pump_status"] == "ON"
    assert control_irrigation(30)["pump_status"] == "OFF"


@pytest.mark.parametrize("threshold", [20, 40, 50])
def test_custom_thresholds_below_equal_above(threshold):
    """Verify irrigation turns ON strictly below threshold and OFF at/above threshold."""
    below = control_irrigation(threshold - 1, threshold=threshold)
    equal = control_irrigation(threshold, threshold=threshold)
    above = control_irrigation(threshold + 1, threshold=threshold)

    assert below["pump_status"] == "ON"
    assert equal["pump_status"] == "OFF"
    assert above["pump_status"] == "OFF"


def test_boundary_thresholds_0_and_100():
    """Verify boundary thresholds 0% and 100% behave accurately."""
    assert control_irrigation(0, threshold=0)["pump_status"] == "OFF"
    assert control_irrigation(99, threshold=100)["pump_status"] == "ON"
    assert control_irrigation(100, threshold=100)["pump_status"] == "OFF"


@pytest.mark.parametrize("invalid_threshold", [True, False, "30", None])
def test_invalid_threshold_types_are_rejected(invalid_threshold):
    """Verify boolean, string, and None thresholds raise TypeError."""
    with pytest.raises(TypeError):
        control_irrigation(25, threshold=invalid_threshold)


@pytest.mark.parametrize(
    "invalid_threshold",
    [-1, 101, float("nan"), float("inf"), float("-inf")],
)
def test_invalid_threshold_values_are_rejected(invalid_threshold):
    """Verify out-of-range and non-finite thresholds raise ValueError."""
    with pytest.raises(ValueError):
        control_irrigation(25, threshold=invalid_threshold)


def test_run_automatic_irrigation_accepts_custom_threshold():
    """Verify run_automatic_irrigation forwards custom threshold to control_irrigation."""
    with patch(
        "smart_agriculture.irrigation.generate_sensor_readings",
        return_value={
            "soil_moisture": 40,
            "temperature": 27.0,
            "humidity": 60,
            "light_intensity": 500,
        },
    ):
        assert run_automatic_irrigation(threshold=30)["pump_status"] == "OFF"
        assert run_automatic_irrigation(threshold=50)["pump_status"] == "ON"


def test_chart_threshold_line_matches_selected_threshold():
    """Verify soil moisture chart plots the horizontal line at the selected threshold."""
    df = pd.DataFrame(
        [
            {"soil_moisture": 25},
            {"soil_moisture": 45},
            {"soil_moisture": 60},
        ]
    )
    fig = create_sensor_chart(
        df,
        column="soil_moisture",
        title="Soil Moisture History",
        ylabel="Moisture (%)",
        color="#1f77b4",
        threshold=45,
    )
    try:
        ax = fig.axes[0]
        threshold_lines = [line for line in ax.get_lines() if line.get_label() == "Threshold (45%)"]
        assert len(threshold_lines) == 1
        assert list(threshold_lines[0].get_ydata()) == [45, 45]
    finally:
        plt.close(fig)


def test_alert_message_reflects_custom_threshold():
    """Verify get_moisture_alert displays the active custom threshold."""
    on_result = control_irrigation(40, threshold=50)
    on_alert = get_moisture_alert(on_result, threshold=50)
    assert on_alert["level"] == "warning"
    assert "50% threshold" in on_alert["message"]

    off_result = control_irrigation(40, threshold=40)
    off_alert = get_moisture_alert(off_result, threshold=40)
    assert off_alert["level"] == "success"
    assert "40% threshold" in off_alert["message"]


def test_dashboard_slider_updates_alert_and_irrigation_status_without_extra_csv_writes():
    """Verify Streamlit slider updates alert & status live while preserving CSV & download."""
    with patch(
        "smart_agriculture.data_manager.get_sensor_history",
        return_value=_mock_history(soil_moisture=40, pump_status="OFF"),
    ), patch("smart_agriculture.data_manager.save_sensor_reading") as mock_save:
        at = AppTest.from_file(str(APP_PATH))
        at.run(timeout=15)

        assert not at.exception
        assert len(at.slider) == 1
        slider = at.slider[0]
        assert slider.label == "Set Soil Moisture Threshold (%)"
        assert slider.min == 0
        assert slider.max == 100
        assert slider.value == 30

        # At default 30%, moisture 40% -> Pump OFF / Optimal banner
        assert any("Soil Moisture Optimal" in s.value and "30%" in s.value for s in at.success)
        assert len(at.warning) == 0
        assert len(at.get("download_button")) == 1

        # Raise threshold to 50% -> moisture 40% immediately triggers LOW MOISTURE ALERT / Pump ON
        at.slider[0].set_value(50).run(timeout=15)
        assert not at.exception
        assert at.slider[0].value == 50
        assert any("LOW MOISTURE ALERT" in w.value and "50%" in w.value for w in at.warning)
        assert len(at.success) == 0

        # Set threshold to 40% (exact match) -> switches back to Optimal / Pump OFF
        at.slider[0].set_value(40).run(timeout=15)
        assert not at.exception
        assert at.slider[0].value == 40
        assert any("Soil Moisture Optimal" in s.value and "40%" in s.value for s in at.success)
        assert len(at.warning) == 0

        # Changing the slider must never write new CSV records
        mock_save.assert_not_called()
