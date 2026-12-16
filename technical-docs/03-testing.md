# 03. Testing & Validation

## Test Suite Overview
All automated tests use `pytest` and run without modifying real project data files (CSV tests use `pytest`'s `tmp_path` fixture).

### 1. Sensor Simulator Tests (`tests/test_sensors.py` — 7 tests)
Covers required keys, valid sensor ranges (`soil_moisture`, `temperature`, `humidity`, `light_intensity`), numeric types, and 100 repeated calls.

### 2. Automatic Irrigation Tests (`tests/test_irrigation.py` — 15 tests)
Covers threshold boundaries (`10`, `20`, `29` → `ON`; `30`, `50`, `100` → `OFF`), invalid range/type inputs (`-5`, `101`, `"25"`, `None`), non-finite float rejection (`NaN`, `+inf`, `-inf`), required output keys, and sensor-to-irrigation integration.

### 3. CSV Data Management Tests (`tests/test_data_manager.py` — 11 tests)
Covers automatic CSV creation, saving sensor readings and irrigation status, timestamps, append-without-overwrite behavior, historical retrieval, missing/empty CSV handling, required CSV columns, and end-to-end sensor → irrigation → CSV integration.

### 4. Dashboard & Low Moisture Alert Tests (`tests/test_dashboard_alerts.py` — 8 tests)
- Unit tests verifying `get_moisture_alert()` against `control_irrigation()` for soil moisture `< 30%` (warning / Pump ON), `== 30%` (success / Pump OFF), `> 30%` (success / Pump OFF), and missing history (`None` → safe info banner).
- Streamlit `AppTest` smoke tests verifying the rendered dashboard warning, success, and empty-history banners match the `irrigation.py` decision without exceptions.

### 5. CSV Download Tests (`tests/test_csv_download.py` — 5 tests)
- Unit tests verifying `export_history_to_csv()` exports all 6 required columns and values accurately, handles empty history safely, and never modifies or deletes the original `sensor_data.csv`.
- Streamlit `AppTest` smoke tests verifying the **Download Sensor History (CSV)** button renders when history exists without creating duplicate records, and shows a helpful empty-state message when no records exist.

### 6. Adjustable Irrigation Threshold Tests (`tests/test_adjustable_threshold.py` — 18 tests)
- Unit tests verifying default threshold (`30%`), custom thresholds (`20%`, `40%`, `50%`, `0%`, `100%`), strict `<` vs `>=` boundaries, invalid threshold rejection (`bool`, `str`, `None`, `-1`, `101`, `NaN`, `+inf`, `-inf`), `run_automatic_irrigation(threshold=...)`, alert threshold text, and Matplotlib threshold line consistency.
- Streamlit `AppTest` smoke test verifying the **Set Soil Moisture Threshold (%)** slider updates the Low Moisture Alert banner and irrigation status live without writing extra CSV records while preserving CSV download.

### How to Run the Complete Test Suite Locally
From the repository root directory:

**Windows (PowerShell):**
```powershell
$env:PYTHONPATH = "src"
python -m pytest tests -v
```

**macOS / Linux:**
```bash
PYTHONPATH=src python -m pytest tests -v
```

### How to Launch the Dashboard Locally
From the repository root directory:
```bash
streamlit run src/smart_agriculture/app.py
```
