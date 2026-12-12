# AI-Powered Smart Home with Predictive Maintenance

An educational ECE/IoT prototype that monitors a **low-voltage DC fan or motor** and uses machine learning to flag unusual operating behaviour. An ESP32 reads sensors and publishes telemetry over MQTT. A Python service stores readings, runs an anomaly detector, and provides a Streamlit dashboard.

> **Safety:** This starter project is designed for an isolated, low-voltage DC demonstration only. Do not connect the prototype directly to household AC wiring or mains appliances. Use a suitably rated isolated power supply, keep wiring supervised, and have any mains integration designed and checked by a qualified professional.

## Features

- ESP32 telemetry: vibration (MPU6050), temperature (DS18B20), and DC voltage/current (INA219).
- MQTT messaging between the ESP32 and Python application.
- Isolation Forest anomaly detection using sensor features.
- Streamlit dashboard for recent readings, appliance status, and alerts.
- CSV logging for later analysis.

The model flags **unusual readings**, not a guaranteed component failure or exact remaining useful life. Validate it with real data before making maintenance decisions.

## Architecture

```text
MPU6050 ─┐
DS18B20 ─┼──> ESP32 ── Wi-Fi / MQTT ──> Python MQTT listener ──> CSV
INA219 ──┘                                      │
                                               ├──> Isolation Forest model
                                               └──> Streamlit dashboard
```

See [`hardware/circuit_diagram.svg`](hardware/circuit_diagram.svg).

## Hardware

| Part | Example | Purpose |
|---|---|---|
| Controller | ESP32 DevKit | Reads sensors and publishes MQTT |
| Vibration | MPU6050 | Acceleration measurements |
| Temperature | DS18B20 + 4.7 kΩ pull-up | Surface/ambient temperature in the demo |
| Power monitor | INA219 | Measures low-voltage DC bus voltage/current |
| Load | Small low-voltage DC fan/motor | Demonstration appliance |
| Supply | Isolated, current-limited DC supply | Powers the demonstration load |

Pin assignments are in `firmware/esp32_smart_home.ino`. Confirm your specific board's pinout and sensor module voltage requirements before wiring.

## Software prerequisites

- Arduino IDE with ESP32 board support
- Arduino libraries: `PubSubClient`, `Adafruit MPU6050`, `Adafruit Unified Sensor`, `Adafruit INA219`, `OneWire`, `DallasTemperature`
- Python 3.10+
- A local MQTT broker such as Mosquitto
- Python packages in `requirements.txt`

## Quick start

### 1. Start an MQTT broker

Install Mosquitto on your computer and start the broker. The default local broker address is `localhost`, port `1883`. For an ESP32 on Wi-Fi, set `MQTT_HOST` in the firmware to your computer's LAN IP address (not `localhost`) and ensure both devices are on the same network.

Do not expose an unauthenticated MQTT broker to the public internet.

### 2. Prepare the Python environment

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Generate demonstration data and train the model

```bash
python machine_learning/generate_demo_data.py
python machine_learning/train_model.py
```

The generated data is synthetic and only verifies that the software pipeline runs. Replace it with readings from your own prototype before evaluating model quality.

### 4. Start the MQTT listener

Set the broker address if needed:

```bash
# Windows PowerShell:
$env:MQTT_HOST="127.0.0.1"
# macOS/Linux:
export MQTT_HOST=127.0.0.1

python backend/mqtt_listener.py
```

The listener appends incoming readings to `data/live_readings.csv` and writes an anomaly score/prediction.

### 5. Start the dashboard

In a second terminal:

```bash
streamlit run dashboard/app.py
```

The dashboard reads `data/live_readings.csv` and refreshes when you press **Refresh**.

### 6. Configure the ESP32

Open `firmware/esp32_smart_home.ino` in Arduino IDE. Edit:

- `WIFI_SSID`
- `WIFI_PASSWORD`
- `MQTT_HOST` (your computer's LAN IP)
- Optional `DEVICE_ID`

Install the listed Arduino libraries, select your ESP32 board and port, then upload. Open Serial Monitor at 115200 baud.

## MQTT message format

Topic: `smart-home/room1/telemetry`

```json
{
  "device_id": "esp32-room1",
  "timestamp_ms": 123456,
  "temperature_c": 29.4,
  "voltage_v": 12.1,
  "current_ma": 210.0,
  "accel_x": 0.01,
  "accel_y": -0.02,
  "accel_z": 9.79,
  "vibration_rms": 0.04
}
```

`vibration_rms` is a simple acceleration-change indicator from the firmware, not a calibrated vibration severity measurement.

## Project folders

```text
hardware/       Circuit diagram
firmware/       ESP32 Arduino firmware
machine_learning/ Synthetic data generator and model training
backend/        MQTT receiver and prediction/logging
dashboard/      Streamlit dashboard
data/           CSV files created at runtime
```

## Limitations and next steps

1. Collect labelled data under safe, repeatable normal and abnormal test conditions.
2. Use a suitable sensor mounting method and calibrate readings.
3. Evaluate precision, recall, false alarms, and performance on unseen runs.
4. Add appliance-specific models rather than assuming one model fits every appliance.
5. Add secure MQTT authentication/TLS before deployment beyond a trusted lab network.
6. Do not use this prototype as a safety controller. Keep independent physical protection in place.

## License

Choose a license before publishing if you want others to reuse your code. For a student portfolio, MIT is a common permissive option; understand its terms before adding it.
