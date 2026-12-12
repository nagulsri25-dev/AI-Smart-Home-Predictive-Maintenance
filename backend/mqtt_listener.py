"""Subscribe to ESP32 MQTT telemetry, score it, and append to CSV."""
from pathlib import Path
from datetime import datetime, timezone
import json
import os
import joblib
import pandas as pd
import paho.mqtt.client as mqtt

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "machine_learning" / "isolation_forest.joblib"
OUT = ROOT / "data" / "live_readings.csv"
TOPIC = os.getenv("MQTT_TOPIC", "smart-home/room1/telemetry")
HOST = os.getenv("MQTT_HOST", "127.0.0.1")
PORT = int(os.getenv("MQTT_PORT", "1883"))
FEATURES = ["temperature_c", "voltage_v", "current_ma", "vibration_rms"]

if not MODEL_PATH.exists():
    raise SystemExit("Model missing. Run generate_demo_data.py and train_model.py first.")
model = joblib.load(MODEL_PATH)
OUT.parent.mkdir(parents=True, exist_ok=True)

def on_connect(client, userdata, flags, reason_code, properties):
    print("MQTT connected:", reason_code)
    client.subscribe(TOPIC)

def on_message(client, userdata, msg):
    try:
        row = json.loads(msg.payload.decode("utf-8"))
        row["received_at"] = datetime.now(timezone.utc).isoformat()
        features = pd.DataFrame([[float(row[k]) for k in FEATURES]], columns=FEATURES)
        # IsolationForest: +1 = inlier, -1 = anomaly.
        row["anomaly_score"] = float(model.decision_function(features)[0])
        row["prediction"] = "NORMAL" if int(model.predict(features)[0]) == 1 else "CHECK"
        row["alert"] = row["prediction"] == "CHECK"

        new_df = pd.DataFrame([row])
        header = not OUT.exists()
        new_df.to_csv(OUT, mode="a", header=header, index=False)
        print(row["received_at"], row["device_id"], row["prediction"])
    except Exception as exc:
        print("Could not process message:", exc)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
print(f"Listening on {HOST}:{PORT}, topic={TOPIC}")
client.connect(HOST, PORT, 60)
client.loop_forever()
