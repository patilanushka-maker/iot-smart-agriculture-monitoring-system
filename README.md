# IoT-Enabled Smart Agriculture Monitoring System

A modular, production-structured Python application that simulates agricultural sensor telemetry, automates threshold-based irrigation control, persists historical readings to CSV, and presents operational insights through an interactive Streamlit dashboard.

> **Simulation Notice:** All sensor readings in this repository are software-simulated using Python's standard `random` module. No physical IoT sensors, microcontrollers (such as ESP32 or Arduino), or physical water pumps are connected.

---

## Executive Summary

Agricultural irrigation managed manually often wastes water through over-irrigation or stresses crops through delayed watering. Prototyping automated irrigation software typically requires physical hardware and cloud infrastructure, which slows down iteration and increases cost.

This project provides a self-contained, fully tested Python reference implementation of a smart agriculture monitoring pipeline. It demonstrates clean software architecture (`src/` package layout), deterministic business rules with strict input validation, local CSV data persistence, real-time alert banners, interactive threshold tuning, and a 64-test automated verification suite.

---

## Key Capabilities

- **Simulated Environmental Telemetry:** Generates realistic on-demand readings for Soil Moisture (0 to 100%), Temperature (10.0 to 45.0 C), Relative Humidity (20 to 100%), and Light Intensity (0 to 1200 lux).
- **Automated Irrigation Decision Engine:** Evaluates soil moisture against a configurable threshold (default 30%). Turns the simulated pump `ON` when moisture is strictly below the threshold and `OFF` when moisture is at or above the threshold.
- **Adjustable Threshold Control:** Interactive slider (`Set Soil Moisture Threshold (%)`, 0 to 100%) that immediately updates pump status, the alert banner, and the chart threshold line without writing duplicate CSV records.
- **Low Moisture Alert System:** Prominent dashboard banner driven directly by the core irrigation module (`irrigation.py`) so decision rules are never duplicated. Displays a warning when irrigation is required, a confirmation banner when moisture is sufficient, and a safe informational prompt when no data exists.
- **CSV Persistence and One-Click Export:** Appends timestamped readings to `data/sensor_data.csv` without overwriting previous history, and provides an in-memory `Download Sensor History (CSV)` button (`sensor_history.csv`) that never alters the underlying file.
- **Historical Visualization:** Displays a newest-first tabular log alongside four Matplotlib trend charts (Soil Moisture with active threshold line, Temperature, Humidity, and Light Intensity).

---

## Dashboard Walkthrough

### 1. Dashboard Overview and Optimal Moisture State
Header controls, adjustable threshold slider, optimal moisture confirmation banner, and live four-sensor metric cards.

![Dashboard Overview and Optimal Moisture State](Images/dashboard-overview-optimal.jpg)

### 2. Low Moisture Alert and Pump ON State
When the threshold is raised above the current soil moisture reading (or when soil moisture drops below the threshold), the dashboard immediately highlights the Low Moisture Alert banner and switches the Automatic Irrigation Status to `ON`.

![Low Moisture Alert and Pump ON State](Images/low-moisture-alert-pump-on.jpg)

### 3. Automatic Irrigation Status and Historical CSV Table
Displays current pump status, threshold comparison, newest-first historical telemetry records, and the one-click CSV download control.

![Automatic Irrigation Status and Historical Sensor Data](Images/irrigation-status-and-history.jpg)

### 4. Soil Moisture and Temperature Trend Charts
Tracks soil moisture over time against the active dashed threshold line alongside temperature trends.

![Soil Moisture and Temperature History Charts](Images/charts-moisture-temperature.jpg)

### 5. Humidity and Light Intensity Trend Charts
Tracks relative humidity and ambient light intensity across recorded readings.

![Humidity and Light Intensity History Charts](Images/charts-humidity-light.jpg)

---

## System Architecture and Data Flow

The codebase follows the standard Python `src/` package layout to separate application logic, tests, documentation, and local runtime data.

```text
User clicks "Generate New Sensor Reading" in app.py
                        |
                        v
      sensor_simulator.generate_sensor_readings()
                        |
                        v
      irrigation.control_irrigation(soil_moisture, threshold)
                        |
                        v
      data_manager.save_sensor_reading(readings, irrigation_result)
                        |
                        v
               data/sensor_data.csv
                        |
                        v
      data_manager.get_sensor_history() --> Table, Charts, and CSV Download
```

### Core Modules

| Module | Path | Responsibility |
| :--- | :--- | :--- |
| Sensor Simulator | `src/smart_agriculture/sensor_simulator.py` | Generates bounded readings for soil moisture, temperature, humidity, and light intensity. |
| Irrigation Control | `src/smart_agriculture/irrigation.py` | Validates moisture and threshold inputs (0 to 100%) and computes pump `ON`/`OFF` decisions. |
| Data Manager | `src/smart_agriculture/data_manager.py` | Appends timestamped records to `data/sensor_data.csv`, loads history, and exports CSV text in memory. |
| Streamlit Dashboard | `src/smart_agriculture/app.py` | Renders UI controls, live metrics, Low Moisture Alert banner, history table, CSV download, and Matplotlib charts. |

---

## Technology Stack

- **Language:** Python 3.10+
- **Standard Library:** `random`, `math`, `csv`, `io`, `datetime`, `pathlib`
- **Dashboard Framework:** Streamlit
- **Data Processing:** Pandas
- **Visualization:** Matplotlib (`Agg` non-interactive backend for thread-safe rendering)
- **Automated Testing:** Pytest and Streamlit `AppTest`

---

## Project Structure

```text
IoT-Enabled Smart Agriculture Monitoring System/
├── src/
│   └── smart_agriculture/
│       ├── __init__.py              # Package initialization and version metadata
│       ├── app.py                   # Streamlit monitoring dashboard
│       ├── sensor_simulator.py      # Simulated sensor reading generators
│       ├── irrigation.py            # Configurable threshold irrigation logic
│       └── data_manager.py          # CSV persistence, history loading, and CSV export
├── data/
│   └── .gitkeep                     # Runtime directory where sensor_data.csv is created
├── Images/
│   ├── dashboard-overview-optimal.jpg
│   ├── low-moisture-alert-pump-on.jpg
│   ├── irrigation-status-and-history.jpg
│   ├── charts-moisture-temperature.jpg
│   └── charts-humidity-light.jpg
├── tests/
│   ├── test_sensors.py              # Sensor range, schema, and numeric type tests
│   ├── test_irrigation.py           # Threshold rules, input validation, and integration tests
│   ├── test_data_manager.py         # CSV creation, append, and retrieval tests
│   ├── test_dashboard_alerts.py     # Low Moisture Alert unit and AppTest tests
│   ├── test_csv_download.py         # CSV export unit and AppTest tests
│   └── test_adjustable_threshold.py # Adjustable threshold unit and AppTest tests
├── technical-docs/
│   ├── 01-project-overview.md       # Project scope and completed phase summary
│   ├── 02-system-architecture.md    # Module architecture and data flow
│   └── 03-testing.md                # Test coverage and verification commands
├── .gitignore                       # Excludes caches, venvs, IDE files, secrets, and runtime CSVs
├── requirements.txt                 # Project dependencies
├── README.md                        # Project overview and documentation
└── LICENSE                          # MIT License
```

---

## Getting Started

### Prerequisites

- Python 3.10 or higher
- `pip` package manager

### Installation

Clone the repository and install dependencies from the project root:

```bash
git clone https://github.com/patilanushka-maker/iot-smart-agriculture-monitoring-system.git
cd iot-smart-agriculture-monitoring-system
pip install -r requirements.txt
```

### Launching the Dashboard

From the project root directory:

```bash
streamlit run src/smart_agriculture/app.py
```

Open the local URL shown in the terminal (default: `http://localhost:8501`). Click **Generate New Sensor Reading** to collect a sample and use the **Set Soil Moisture Threshold (%)** slider to test live pump status and alert transitions.

---

## Irrigation Logic and Input Validation

- **Default Threshold:** `30%` (`SOIL_MOISTURE_THRESHOLD = 30`).
- **Decision Rule:**
  - `soil_moisture < threshold`: Pump `ON` (`"Soil is dry. Irrigation required."`).
  - `soil_moisture >= threshold`: Pump `OFF` (`"Soil moisture is sufficient. Irrigation not required."`).
- **Strict Validation:** Both `soil_moisture` and `threshold` reject booleans, strings, and `None` with `TypeError`, and reject `NaN`, positive/negative infinity, and numbers outside `0` to `100` with `ValueError`.

---

## Automated Testing

Run the full test suite from the project root directory:

**Windows (PowerShell):**
```powershell
$env:PYTHONPATH = "src"
python -m pytest tests -v
```

**macOS / Linux:**
```bash
PYTHONPATH=src python -m pytest tests -v
```

### Verified Test Coverage (64 Tests Passing)

| Test Suite | Tests | Scope |
| :--- | :---: | :--- |
| `tests/test_sensors.py` | 7 | Sensor keys, numeric types, parameter ranges, repeated calls |
| `tests/test_irrigation.py` | 15 | Default 30% boundary checks, invalid type/range/non-finite rejection, sensor integration |
| `tests/test_data_manager.py` | 11 | Auto-creation, append-without-overwrite, timestamps, missing/empty CSV handling |
| `tests/test_dashboard_alerts.py` | 8 | Low Moisture Alert unit tests and Streamlit `AppTest` banner verification |
| `tests/test_csv_download.py` | 5 | In-memory CSV export, original file preservation, empty-history UI behavior |
| `tests/test_adjustable_threshold.py` | 18 | Custom thresholds (0 to 100%), invalid threshold rejection, chart line sync, live slider `AppTest` |
| **Total** | **64** | **64 passed, 0 failed** |

---

## Security and Configuration

- This application requires no external API keys, database credentials, or cloud tokens.
- All `.env` files are excluded in `.gitignore` so future environment secrets are never committed to version control.
- Local IDE configuration (`.vscode/`) and runtime CSV output (`data/sensor_data.csv`) are excluded from Git tracking.

---

## Limitations and Future Roadmap

### Current Limitations
- **Simulated Telemetry Only:** Readings are randomly generated in software rather than read from physical sensors.
- **On-Demand Sampling:** New readings are recorded when the user clicks the generate button rather than via a continuous background stream.
- **Local File Storage:** Data is persisted in a single local CSV file without multi-user database concurrency.

### Planned Future Improvements
- Hardware integration with physical microcontrollers (ESP32/Arduino) over Serial, HTTP, or MQTT.
- Optional automatic periodic polling mode in the dashboard.
- Crop-specific moisture threshold presets and date-range filtering for historical analytics.

---

## Documentation

Additional technical documentation is available in `technical-docs/`:
- [01-project-overview.md](technical-docs/01-project-overview.md)
- [02-system-architecture.md](technical-docs/02-system-architecture.md)
- [03-testing.md](technical-docs/03-testing.md)

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for full details.
