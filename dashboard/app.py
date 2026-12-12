"""Simple Streamlit dashboard for the smart-home demo."""
from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / "data" / "live_readings.csv"
DEMO = ROOT / "data" / "demo_readings.csv"

st.set_page_config(page_title="AI Smart Home Monitor", page_icon="🏠", layout="wide")
st.title("🏠 AI-Powered Smart Home Monitor")
st.caption("Educational prototype • anomaly detection is an advisory signal, not a safety system.")

if st.button("Refresh readings"):
    st.rerun()

source = LIVE if LIVE.exists() else DEMO
if not source.exists():
    st.info("No readings found yet. Generate demo data or start the ESP32 MQTT listener.")
    st.stop()

df = pd.read_csv(source)
if df.empty:
    st.warning("The readings file is empty.")
    st.stop()

latest = df.iloc[-1]
status = str(latest.get("prediction", "DEMO DATA"))
if status == "NORMAL":
    st.success("Latest model result: NORMAL")
elif status == "CHECK":
    st.warning("Latest model result: CHECK — investigate the appliance")
else:
    st.info("Showing synthetic demonstration data. Connect the ESP32 for live readings.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Temperature", f"{latest.get('temperature_c', float('nan')):.1f} °C")
c2.metric("DC voltage", f"{latest.get('voltage_v', float('nan')):.2f} V")
c3.metric("Current", f"{latest.get('current_ma', float('nan')):.1f} mA")
c4.metric("Vibration feature", f"{latest.get('vibration_rms', float('nan')):.4f}")

st.subheader("Sensor trends")
for col, title in [
    ("temperature_c", "Temperature (°C)"),
    ("current_ma", "Current (mA)"),
    ("vibration_rms", "Vibration feature"),
]:
    if col in df.columns:
        fig = px.line(df.tail(300), y=col, title=title)
        st.plotly_chart(fig, use_container_width=True)

if "prediction" in df.columns:
    st.subheader("Recent maintenance flags")
    flagged = df[df["prediction"] == "CHECK"].tail(20)
    if flagged.empty:
        st.write("No anomaly flags in the available rows.")
    else:
        st.dataframe(flagged, use_container_width=True)

st.subheader("Latest readings")
st.dataframe(df.tail(30), use_container_width=True)
st.caption(f"Data source: {source.relative_to(ROOT)}")
