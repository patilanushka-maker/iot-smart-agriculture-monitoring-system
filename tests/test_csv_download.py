"""Automated tests for Phase 7B: Download Sensor History as CSV."""

import csv
import io
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from smart_agriculture.data_manager import (
    CSV_COLUMNS,
    export_history_to_csv,
    get_sensor_history,
    save_sensor_reading,
)

APP_PATH = Path(__file__).resolve().parents[1] / "src" / "smart_agriculture" / "app.py"


def _sample_history():
    """Return multiple historical records for CSV export testing."""
    return [
        {
            "timestamp": "2026-12-16T12:00:00",
            "soil_moisture": 22,
            "temperature": 29.4,
            "humidity": 58,
            "light_intensity": 740,
            "pump_status": "ON",
        },
        {
            "timestamp": "2026-12-16T12:05:00",
            "soil_moisture": 54,
            "temperature": 26.1,
            "humidity": 71,
            "light_intensity": 490,
            "pump_status": "OFF",
        },
    ]


def test_export_history_to_csv_multiple_records_columns_and_values():
    """Verify exported CSV contains exact columns and all historical record values."""
    history = _sample_history()
    csv_text = export_history_to_csv(history)

    reader = list(csv.DictReader(io.StringIO(csv_text)))
    assert len(reader) == 2
    assert list(reader[0].keys()) == CSV_COLUMNS

    assert reader[0]["timestamp"] == "2026-12-16T12:00:00"
    assert reader[0]["soil_moisture"] == "22"
    assert reader[0]["temperature"] == "29.4"
    assert reader[0]["humidity"] == "58"
    assert reader[0]["light_intensity"] == "740"
    assert reader[0]["pump_status"] == "ON"

    assert reader[1]["timestamp"] == "2026-12-16T12:05:00"
    assert reader[1]["soil_moisture"] == "54"
    assert reader[1]["temperature"] == "26.1"
    assert reader[1]["humidity"] == "71"
    assert reader[1]["light_intensity"] == "490"
    assert reader[1]["pump_status"] == "OFF"


def test_export_history_to_csv_empty_history():
    """Verify empty sensor history returns an empty string safely."""
    assert export_history_to_csv([]) == ""


def test_export_does_not_modify_original_csv_file(tmp_path):
    """Verify exporting history never modifies or deletes the original CSV file."""
    csv_file = tmp_path / "sensor_data.csv"
    save_sensor_reading(
        {"soil_moisture": 25, "temperature": 28.0, "humidity": 60, "light_intensity": 700},
        {"soil_moisture": 25, "pump_status": "ON", "message": "Soil is dry."},
        file_path=csv_file,
    )
    original_content = csv_file.read_text(encoding="utf-8")

    history = get_sensor_history(file_path=csv_file)
    exported = export_history_to_csv(history)

    assert len(exported) > 0
    assert csv_file.exists()
    assert csv_file.read_text(encoding="utf-8") == original_content


def test_dashboard_apptest_csv_download_button_and_no_extra_records():
    """Verify dashboard renders CSV download button without creating extra records."""
    history = _sample_history()
    with patch("smart_agriculture.data_manager.get_sensor_history", return_value=history), \
         patch("smart_agriculture.data_manager.save_sensor_reading") as mock_save:
        at = AppTest.from_file(str(APP_PATH))
        at.run(timeout=15)

        assert not at.exception
        # Confirm download button is rendered with the expected label
        download_buttons = at.get("download_button")
        assert len(download_buttons) == 1
        assert download_buttons[0].label == "Download Sensor History (CSV)"

        # Confirm Low Moisture Alert / Optimal banner is still rendered (latest record is 54% -> OFF)
        assert any("Soil Moisture Optimal" in s.value for s in at.success)

        # Confirm normal reruns / rendering for download do not write extra sensor records
        at.run(timeout=15)
        assert not at.exception
        mock_save.assert_not_called()


def test_dashboard_apptest_empty_history_hides_download_and_shows_message():
    """Verify empty sensor history shows a helpful message and no broken download button."""
    with patch("smart_agriculture.data_manager.get_sensor_history", return_value=[]):
        at = AppTest.from_file(str(APP_PATH))
        at.run(timeout=15)

        assert not at.exception
        assert len(at.get("download_button")) == 0
        info_texts = [i.value for i in at.info]
        assert any("available to download" in text for text in info_texts)
