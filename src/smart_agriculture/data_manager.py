"""CSV data management module for the Smart Agriculture Monitoring System.

Saves simulated sensor readings and automatic irrigation decisions to a CSV
file and retrieves historical records using Python's built-in csv, datetime,
and pathlib modules.
"""

import csv
import io
from datetime import datetime
from pathlib import Path

from smart_agriculture.irrigation import control_irrigation
from smart_agriculture.sensor_simulator import generate_sensor_readings

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CSV_PATH = PROJECT_ROOT / "data" / "sensor_data.csv"

CSV_COLUMNS = [
    "timestamp",
    "soil_moisture",
    "temperature",
    "humidity",
    "light_intensity",
    "pump_status",
]


def _parse_number(value):
    """Convert a numeric CSV string into an int when whole, otherwise float."""
    number = float(value)
    return int(number) if number.is_integer() else number


def save_sensor_reading(readings, irrigation_result, file_path=DEFAULT_CSV_PATH):
    """Append a sensor reading and irrigation decision to a CSV file.

    Creates the parent directory and CSV file with headers automatically if
    they do not exist yet. Existing records are preserved.

    Args:
        readings (dict): Sensor readings from generate_sensor_readings().
        irrigation_result (dict): Decision from control_irrigation().
        file_path (Path | str): Target CSV file path (defaults to data/sensor_data.csv).

    Returns:
        dict: The saved record including the generated timestamp.
    """
    csv_path = Path(file_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    write_header = not csv_path.exists() or csv_path.stat().st_size == 0

    record = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "soil_moisture": readings["soil_moisture"],
        "temperature": readings["temperature"],
        "humidity": readings["humidity"],
        "light_intensity": readings["light_intensity"],
        "pump_status": irrigation_result["pump_status"],
    }

    with csv_path.open(mode="a", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_COLUMNS)
        if write_header:
            writer.writeheader()
        writer.writerow(record)

    return record


def get_sensor_history(file_path=DEFAULT_CSV_PATH):
    """Read saved historical sensor and irrigation records from a CSV file.

    Args:
        file_path (Path | str): Source CSV file path (defaults to data/sensor_data.csv).

    Returns:
        list[dict]: Saved records with numeric fields parsed, or an empty list
        if the CSV file does not exist or is empty.
    """
    csv_path = Path(file_path)
    if not csv_path.exists() or csv_path.stat().st_size == 0:
        return []

    history = []
    with csv_path.open(mode="r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        if not reader.fieldnames:
            return []

        for row in reader:
            if not row or not row.get("timestamp"):
                continue
            history.append(
                {
                    "timestamp": row["timestamp"],
                    "soil_moisture": _parse_number(row["soil_moisture"]),
                    "temperature": float(row["temperature"]),
                    "humidity": _parse_number(row["humidity"]),
                    "light_intensity": _parse_number(row["light_intensity"]),
                    "pump_status": row["pump_status"],
                }
            )

    return history


def export_history_to_csv(history):
    """Convert historical sensor records into an in-memory CSV string.

    Uses CSV_COLUMNS so exported headers match data/sensor_data.csv without
    modifying or deleting the original file on disk.

    Args:
        history (list[dict]): Historical records from get_sensor_history().

    Returns:
        str: CSV-formatted text including header and rows, or an empty string
        if history is empty.
    """
    if not history:
        return ""

    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    for record in history:
        writer.writerow({col: record[col] for col in CSV_COLUMNS})

    return buffer.getvalue()


def record_sensor_and_irrigation(file_path=DEFAULT_CSV_PATH):
    """Generate sensor readings, evaluate irrigation, and save to CSV.

    Integrates sensor_simulator, irrigation, and data_manager without
    duplicating existing logic.

    Args:
        file_path (Path | str): Target CSV file path (defaults to data/sensor_data.csv).

    Returns:
        dict: Combined sensor readings, timestamp, pump status, and message.
    """
    readings = generate_sensor_readings()
    irrigation_result = control_irrigation(readings["soil_moisture"])
    saved_record = save_sensor_reading(readings, irrigation_result, file_path=file_path)

    return {
        "timestamp": saved_record["timestamp"],
        "soil_moisture": readings["soil_moisture"],
        "temperature": readings["temperature"],
        "humidity": readings["humidity"],
        "light_intensity": readings["light_intensity"],
        "pump_status": irrigation_result["pump_status"],
        "message": irrigation_result["message"],
    }
