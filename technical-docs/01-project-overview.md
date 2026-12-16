# 01. Project Overview

## Purpose
The **IoT-Enabled Smart Agriculture Monitoring System** is a beginner-friendly Python project designed to simulate agricultural environmental monitoring, automate irrigation decisions with a configurable threshold, log historical CSV data, and display real-time monitoring insights in a Streamlit dashboard.

> **Simulation Notice:** All sensor readings are generated in software via Python's `random` module. There is no physical IoT hardware or real water pump connected.

## Scope & Design Principles
- **Beginner-Friendly:** Simple, readable Python functions with clear separation of concerns and no unnecessary classes.
- **Lightweight:** Uses Python's standard library (`random`, `math`, `csv`, `io`, `datetime`, `pathlib`) plus minimal dependencies (`streamlit`, `pandas`, `matplotlib`, `pytest`) — no Docker, databases, SQL, cloud services, MQTT, or physical hardware.
- **Standard Layout:** Uses the Python `src/` layout (`src/smart_agriculture/`) to keep application source code cleanly separated from tests, data, screenshots, and documentation.

## Completed Project Phases (1–7C)
- **Phase 1 (Complete):** Clean folder and Python package structure setup.
- **Phase 2 (Complete):** Sensor data simulation (`sensor_simulator.py`) and automated unit testing (`tests/test_sensors.py`).
- **Phase 3 (Complete):** Automatic irrigation control (`irrigation.py`), sensor-to-irrigation integration, strict input validation, and automated testing (`tests/test_irrigation.py`).
- **Phase 4 (Complete):** CSV data storage and history retrieval (`data_manager.py`) and automated testing (`tests/test_data_manager.py`).
- **Phase 5 (Complete):** Interactive Streamlit dashboard (`app.py`) with live sensor cards, irrigation status indicators, historical CSV table, and Matplotlib trend charts.
- **Phase 7A (Complete):** Prominent Low Moisture Alert banner driven directly by `irrigation.py` (`tests/test_dashboard_alerts.py`).
- **Phase 7B (Complete):** In-memory CSV export and **Download Sensor History (CSV)** button (`tests/test_csv_download.py`).
- **Phase 7C (Complete):** Adjustable soil moisture threshold (`0–100%`, default `30%`) across irrigation logic, dashboard slider, alerts, and chart threshold line (`tests/test_adjustable_threshold.py`).
