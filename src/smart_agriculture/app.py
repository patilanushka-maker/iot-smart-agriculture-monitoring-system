"""Streamlit dashboard for the IoT-Enabled Smart Agriculture Monitoring System.

Connects sensor simulation, automatic irrigation control, and CSV data
management into a clean, beginner-friendly monitoring dashboard.
"""

import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[1]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from smart_agriculture.data_manager import (
    export_history_to_csv,
    get_sensor_history,
    save_sensor_reading,
)
from smart_agriculture.irrigation import SOIL_MOISTURE_THRESHOLD, control_irrigation
from smart_agriculture.sensor_simulator import generate_sensor_readings


def get_moisture_alert(irrigation_result, threshold=SOIL_MOISTURE_THRESHOLD):
    """Build a dashboard alert directly from the irrigation.py decision.

    Reuses the pump_status and message returned by control_irrigation()
    so alert logic is never duplicated.

    Args:
        irrigation_result (dict | None): Result from control_irrigation(),
            or None if no sensor history is available yet.
        threshold (int | float): Active soil moisture threshold percentage
            (defaults to SOIL_MOISTURE_THRESHOLD = 30).

    Returns:
        dict: Alert payload with keys 'level' ('warning', 'success', or 'info')
        and 'message' (str).
    """
    if irrigation_result is None:
        return {
            "level": "info",
            "message": (
                "No sensor data available yet. Click 'Generate New Sensor Reading' "
                "to check soil moisture and irrigation status."
            ),
        }

    moisture = irrigation_result["soil_moisture"]
    pump_status = irrigation_result["pump_status"]
    recommendation = irrigation_result["message"]

    if pump_status == "ON":
        return {
            "level": "warning",
            "message": (
                f"LOW MOISTURE ALERT: Soil moisture is {moisture}% "
                f"(below {threshold}% threshold). "
                f"Pump is ON — {recommendation}"
            ),
        }

    return {
        "level": "success",
        "message": (
            f"Soil Moisture Optimal: Soil moisture is {moisture}% "
            f"(at or above {threshold}% threshold). "
            f"Pump is OFF — {recommendation}"
        ),
    }


def create_sensor_chart(df, column, title, ylabel, color, threshold=None):
    """Build a simple Matplotlib line chart for a single sensor parameter."""
    fig, ax = plt.subplots(figsize=(6, 3.2))
    x_values = range(1, len(df) + 1)

    ax.plot(x_values, df[column], marker="o", linewidth=2, color=color)

    if threshold is not None:
        ax.axhline(
            y=threshold,
            color="#d9534f",
            linestyle="--",
            linewidth=1.2,
            label=f"Threshold ({threshold}%)",
        )
        ax.legend(loc="upper right", fontsize=8)

    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xlabel("Reading #", fontsize=9)
    ax.set_ylabel(ylabel, fontsize=9)
    ax.grid(True, linestyle="--", alpha=0.4)
    fig.tight_layout()
    return fig


def render_dashboard():
    """Render the Streamlit monitoring dashboard."""
    st.set_page_config(
        page_title="IoT-Enabled Smart Agriculture Monitoring System",
        layout="wide",
    )

    # A. HEADER
    st.title("IoT-Enabled Smart Agriculture Monitoring System")
    st.write(
        "Simulated agricultural sensor monitoring, automatic irrigation control, "
        "and historical CSV data tracking."
    )

    # Adjustable irrigation threshold control (persists across reruns)
    selected_threshold = st.slider(
        "Set Soil Moisture Threshold (%)",
        min_value=0,
        max_value=100,
        value=SOIL_MOISTURE_THRESHOLD,
        key="soil_moisture_threshold",
    )

    # Generate a new reading ONLY when the button is clicked (prevents duplicate writes on rerun)
    generate_clicked = st.button("Generate New Sensor Reading", type="primary")
    if generate_clicked:
        readings = generate_sensor_readings()
        irrigation_result = control_irrigation(
            readings["soil_moisture"],
            threshold=selected_threshold,
        )
        saved_record = save_sensor_reading(readings, irrigation_result)

        st.session_state["latest_readings"] = readings
        st.session_state["latest_irrigation"] = irrigation_result
        st.session_state["latest_timestamp"] = saved_record["timestamp"]

    history = get_sensor_history()

    # Determine latest reading to display without generating new records
    latest_readings = st.session_state.get("latest_readings")
    latest_timestamp = st.session_state.get("latest_timestamp")

    if latest_readings is None and history:
        last_record = history[-1]
        latest_readings = {
            "soil_moisture": last_record["soil_moisture"],
            "temperature": last_record["temperature"],
            "humidity": last_record["humidity"],
            "light_intensity": last_record["light_intensity"],
        }
        latest_timestamp = last_record["timestamp"]

    # Always evaluate irrigation status against the currently selected threshold
    latest_irrigation = (
        control_irrigation(latest_readings["soil_moisture"], threshold=selected_threshold)
        if latest_readings is not None
        else None
    )

    status_col1, status_col2 = st.columns(2)
    with status_col1:
        st.caption(
            f"Monitoring Status: **Active (Simulated Sensors)** | "
            f"Active Threshold: **{selected_threshold}%**"
        )
    with status_col2:
        if latest_timestamp:
            st.caption(
                f"Total Saved Records: **{len(history)}** | "
                f"Last Reading: **{latest_timestamp}**"
            )
        else:
            st.caption("Total Saved Records: **0** | Waiting for first reading")

    # PROMINENT LOW MOISTURE ALERT BANNER (driven directly by irrigation.py decision)
    moisture_alert = get_moisture_alert(latest_irrigation, threshold=selected_threshold)
    if moisture_alert["level"] == "warning":
        st.warning(moisture_alert["message"])
    elif moisture_alert["level"] == "success":
        st.success(moisture_alert["message"])
    else:
        st.info(moisture_alert["message"])

    st.divider()

    # B. SENSOR MONITORING CARDS
    st.subheader("Live Sensor Readings")
    if latest_readings is not None:
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Soil Moisture", f"{latest_readings['soil_moisture']}%")
        col2.metric("Temperature", f"{latest_readings['temperature']} °C")
        col3.metric("Humidity", f"{latest_readings['humidity']}%")
        col4.metric("Light Intensity", f"{latest_readings['light_intensity']} lux")
    else:
        st.info(
            "No sensor readings available yet. Click **Generate New Sensor Reading** "
            "above to collect the first sample."
        )

    st.divider()

    # C. IRRIGATION STATUS
    st.subheader("Automatic Irrigation Status")
    if latest_irrigation is not None:
        pump_status = latest_irrigation["pump_status"]
        moisture_value = latest_irrigation["soil_moisture"]
        recommendation = latest_irrigation["message"]

        irr_col1, irr_col2 = st.columns([1, 2])
        with irr_col1:
            st.metric(
                label="Pump Status",
                value=pump_status,
                delta=f"Soil Moisture: {moisture_value}% (Threshold: {selected_threshold}%)",
                delta_color="off",
            )
        with irr_col2:
            if pump_status == "ON":
                st.warning(f"**Pump ON** — {recommendation}")
            else:
                st.success(f"**Pump OFF** — {recommendation}")
    else:
        st.info("Irrigation status will appear once a sensor reading is generated.")

    st.divider()

    # D. HISTORICAL SENSOR DATA
    st.subheader("Historical Sensor Data")
    if history:
        df = pd.DataFrame(history)
        display_df = df.iloc[::-1].rename(
            columns={
                "timestamp": "Timestamp",
                "soil_moisture": "Soil Moisture (%)",
                "temperature": "Temperature (°C)",
                "humidity": "Humidity (%)",
                "light_intensity": "Light Intensity (lux)",
                "pump_status": "Pump Status",
            }
        )
        st.dataframe(display_df, width="stretch", hide_index=True)

        csv_export = export_history_to_csv(history)
        st.download_button(
            label="Download Sensor History (CSV)",
            data=csv_export,
            file_name="sensor_history.csv",
            mime="text/csv",
        )
    else:
        st.info(
            "No historical sensor records available to download yet. Generate a sensor "
            "reading to start recording history in `data/sensor_data.csv`."
        )

    st.divider()

    # E. SENSOR CHARTS
    st.subheader("Sensor History Charts")
    if history:
        chart_df = pd.DataFrame(history)

        row1_col1, row1_col2 = st.columns(2)
        with row1_col1:
            fig_moisture = create_sensor_chart(
                chart_df,
                column="soil_moisture",
                title="Soil Moisture History",
                ylabel="Moisture (%)",
                color="#1f77b4",
                threshold=selected_threshold,
            )
            st.pyplot(fig_moisture)
            plt.close(fig_moisture)

        with row1_col2:
            fig_temp = create_sensor_chart(
                chart_df,
                column="temperature",
                title="Temperature History",
                ylabel="Temperature (°C)",
                color="#ff7f0e",
            )
            st.pyplot(fig_temp)
            plt.close(fig_temp)

        row2_col1, row2_col2 = st.columns(2)
        with row2_col1:
            fig_humidity = create_sensor_chart(
                chart_df,
                column="humidity",
                title="Humidity History",
                ylabel="Humidity (%)",
                color="#2ca02c",
            )
            st.pyplot(fig_humidity)
            plt.close(fig_humidity)

        with row2_col2:
            fig_light = create_sensor_chart(
                chart_df,
                column="light_intensity",
                title="Light Intensity History",
                ylabel="Light (lux)",
                color="#9467bd",
            )
            st.pyplot(fig_light)
            plt.close(fig_light)
    else:
        st.info("Sensor charts will be displayed once historical data is available.")


if __name__ == "__main__":
    render_dashboard()
