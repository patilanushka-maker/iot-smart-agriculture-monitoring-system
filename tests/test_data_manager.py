"""Unit tests for the CSV data management module."""

import csv

from smart_agriculture.data_manager import (
    CSV_COLUMNS,
    get_sensor_history,
    record_sensor_and_irrigation,
    save_sensor_reading,
)


def _sample_readings(soil_moisture=25, temperature=28.5, humidity=60, light_intensity=700):
    """Return sample sensor readings for testing."""
    return {
        "soil_moisture": soil_moisture,
        "temperature": temperature,
        "humidity": humidity,
        "light_intensity": light_intensity,
    }


def _sample_irrigation(soil_moisture=25, pump_status="ON"):
    """Return a sample irrigation decision for testing."""
    return {
        "soil_moisture": soil_moisture,
        "pump_status": pump_status,
        "message": "Sample message",
    }


def test_csv_file_is_created_automatically(tmp_path):
    """Verify save_sensor_reading creates missing parent folders and CSV file."""
    csv_file = tmp_path / "nested_data" / "sensor_data.csv"
    assert not csv_file.exists()

    save_sensor_reading(_sample_readings(), _sample_irrigation(), file_path=csv_file)

    assert csv_file.exists()


def test_sensor_readings_are_saved_correctly(tmp_path):
    """Verify all four sensor reading values are stored accurately."""
    csv_file = tmp_path / "sensor_data.csv"
    readings = _sample_readings(soil_moisture=42, temperature=31.4, humidity=70, light_intensity=850)
    irrigation = _sample_irrigation(soil_moisture=42, pump_status="OFF")

    save_sensor_reading(readings, irrigation, file_path=csv_file)
    history = get_sensor_history(file_path=csv_file)

    assert len(history) == 1
    assert history[0]["soil_moisture"] == 42
    assert history[0]["temperature"] == 31.4
    assert history[0]["humidity"] == 70
    assert history[0]["light_intensity"] == 850


def test_irrigation_status_is_saved_correctly(tmp_path):
    """Verify pump_status from irrigation_result is saved to CSV."""
    csv_file = tmp_path / "sensor_data.csv"

    save_sensor_reading(_sample_readings(20), _sample_irrigation(20, "ON"), file_path=csv_file)
    save_sensor_reading(_sample_readings(55), _sample_irrigation(55, "OFF"), file_path=csv_file)

    history = get_sensor_history(file_path=csv_file)
    assert history[0]["pump_status"] == "ON"
    assert history[1]["pump_status"] == "OFF"


def test_timestamp_is_included(tmp_path):
    """Verify saved records contain a non-empty timestamp string."""
    csv_file = tmp_path / "sensor_data.csv"
    record = save_sensor_reading(_sample_readings(), _sample_irrigation(), file_path=csv_file)

    assert isinstance(record["timestamp"], str)
    assert len(record["timestamp"]) > 0

    history = get_sensor_history(file_path=csv_file)
    assert history[0]["timestamp"] == record["timestamp"]


def test_multiple_records_are_appended(tmp_path):
    """Verify multiple calls append new rows to the CSV file."""
    csv_file = tmp_path / "sensor_data.csv"

    for moisture in (15, 35, 75):
        status = "ON" if moisture < 30 else "OFF"
        save_sensor_reading(
            _sample_readings(soil_moisture=moisture),
            _sample_irrigation(soil_moisture=moisture, pump_status=status),
            file_path=csv_file,
        )

    history = get_sensor_history(file_path=csv_file)
    assert len(history) == 3
    assert [row["soil_moisture"] for row in history] == [15, 35, 75]


def test_existing_records_are_not_overwritten(tmp_path):
    """Verify appending a new record preserves earlier records intact."""
    csv_file = tmp_path / "sensor_data.csv"

    first = save_sensor_reading(
        _sample_readings(soil_moisture=18, temperature=24.0),
        _sample_irrigation(soil_moisture=18, pump_status="ON"),
        file_path=csv_file,
    )
    save_sensor_reading(
        _sample_readings(soil_moisture=64, temperature=33.2),
        _sample_irrigation(soil_moisture=64, pump_status="OFF"),
        file_path=csv_file,
    )

    history = get_sensor_history(file_path=csv_file)
    assert len(history) == 2
    assert history[0]["timestamp"] == first["timestamp"]
    assert history[0]["soil_moisture"] == 18
    assert history[0]["temperature"] == 24.0
    assert history[0]["pump_status"] == "ON"


def test_historical_records_can_be_retrieved(tmp_path):
    """Verify get_sensor_history returns a list of dictionaries with all fields."""
    csv_file = tmp_path / "sensor_data.csv"
    save_sensor_reading(_sample_readings(22, 27.5, 58, 610), _sample_irrigation(22, "ON"), file_path=csv_file)

    history = get_sensor_history(file_path=csv_file)
    assert isinstance(history, list)
    assert len(history) == 1
    assert set(history[0].keys()) == set(CSV_COLUMNS)


def test_missing_csv_file_returns_empty_result(tmp_path):
    """Verify get_sensor_history returns an empty list if CSV file does not exist."""
    missing_file = tmp_path / "does_not_exist.csv"
    assert get_sensor_history(file_path=missing_file) == []


def test_empty_csv_file_is_handled_safely(tmp_path):
    """Verify get_sensor_history handles a 0-byte CSV file safely without errors."""
    empty_file = tmp_path / "empty.csv"
    empty_file.write_text("", encoding="utf-8")

    assert get_sensor_history(file_path=empty_file) == []


def test_required_csv_columns_exist(tmp_path):
    """Verify the written CSV header matches the exact required column list."""
    csv_file = tmp_path / "sensor_data.csv"
    save_sensor_reading(_sample_readings(), _sample_irrigation(), file_path=csv_file)

    with csv_file.open(mode="r", newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        header = next(reader)

    assert header == [
        "timestamp",
        "soil_moisture",
        "temperature",
        "humidity",
        "light_intensity",
        "pump_status",
    ]


def test_record_sensor_and_irrigation_integration(tmp_path):
    """Verify full sensor -> irrigation -> CSV integration writes and returns valid data."""
    csv_file = tmp_path / "integrated.csv"
    result = record_sensor_and_irrigation(file_path=csv_file)

    assert csv_file.exists()
    assert 0 <= result["soil_moisture"] <= 100
    assert 10 <= result["temperature"] <= 45
    assert 20 <= result["humidity"] <= 100
    assert 0 <= result["light_intensity"] <= 1200
    assert result["pump_status"] in ("ON", "OFF")
    assert isinstance(result["message"], str)

    history = get_sensor_history(file_path=csv_file)
    assert len(history) == 1
    assert history[0]["pump_status"] == result["pump_status"]
    assert history[0]["soil_moisture"] == result["soil_moisture"]
