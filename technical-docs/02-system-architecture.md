# 02. System Architecture

> **Status:** Phases 1–7C complete (`sensor_simulator.py`, `irrigation.py`, `data_manager.py`, and `app.py`).

## Package Layout (`src/` Layout)
The project places the `smart_agriculture` Python package inside `src/`:
- Prevents accidental imports of unorganized root scripts.
- Keeps application code cleanly separated from `tests/`, `data/`, `screenshots/`, and `technical-docs/`.

## Modules & Responsibilities
| Module | File | Status | Responsibility |
| :--- | :--- | :--- | :--- |
| Package Root | `src/smart_agriculture/__init__.py` | Active | Initializes the `smart_agriculture` package (`__version__ = "0.1.0"`). |
| Sensor Simulator | `src/smart_agriculture/sensor_simulator.py` | **Implemented (Phase 2)** | Generates simulated sensor readings using Python's built-in `random` module. |
| Irrigation Control | `src/smart_agriculture/irrigation.py` | **Implemented (Phase 3 / Phase 4 / Phase 7C)** | Evaluates soil moisture against a configurable threshold (0–100%, default 30%), validates both moisture and threshold inputs, and integrates with `sensor_simulator.py`. |
| Data Manager | `src/smart_agriculture/data_manager.py` | **Implemented (Phase 4 / Phase 7B)** | Appends timestamped sensor & irrigation records to `data/sensor_data.csv`, retrieves history, and exports CSV text in memory via `export_history_to_csv()`. |
| Streamlit Dashboard | `src/smart_agriculture/app.py` | **Implemented (Phase 5)** | Interactive web UI displaying live sensor cards, pump status indicators, historical CSV table, and Matplotlib charts. |

## Implemented Streamlit Dashboard (`app.py`)
- **Launch Command:** `streamlit run src/smart_agriculture/app.py`
- **Functions:**
  - `get_moisture_alert(irrigation_result, threshold=SOIL_MOISTURE_THRESHOLD)`: Maps the `pump_status` and `message` returned by `irrigation.control_irrigation()` into a prominent dashboard banner (`warning` when `ON`, `success` when `OFF`, `info` when history is empty) referencing the active threshold without duplicating threshold logic.
  - `create_sensor_chart(df, column, title, ylabel, color, threshold=None)`: Builds a clean Matplotlib line chart for a sensor parameter (with an optional horizontal threshold line for Soil Moisture synced to the selected threshold).
  - `render_dashboard()`: Renders Header, **Set Soil Moisture Threshold (%)** slider (0–100%, default 30%), prominent Low Moisture Alert Banner, Sensor Monitoring Cards, Automatic Irrigation Status, Historical Sensor Data table + CSV download, and 2×2 Sensor History Charts.
- **Button-Driven Data Generation:**
  - Clicking **Generate New Sensor Reading** invokes `generate_sensor_readings()` → `control_irrigation()` → `save_sensor_reading()` and stores the latest state in `st.session_state`.
  - Normal Streamlit reruns never generate duplicate CSV rows; they only read existing history via `get_sensor_history()`.

## End-to-End Data Flow
```text
[User clicks "Generate New Sensor Reading" in app.py]
                         |
                         v
       sensor_simulator.generate_sensor_readings()
                         |
                         v
       irrigation.control_irrigation(soil_moisture)
                         |
                         v
       data_manager.save_sensor_reading(readings, irrigation_result)
                         |
                         v
               data/sensor_data.csv
                         |
                         v
       data_manager.get_sensor_history() ---> app.py (Table + Matplotlib Charts)
```
