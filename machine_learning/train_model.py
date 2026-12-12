"""Train an Isolation Forest on the synthetic/collected baseline dataset."""
from pathlib import Path
import json
import joblib
import pandas as pd
from sklearn.ensemble import IsolationForest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "demo_readings.csv"
MODEL = Path(__file__).with_name("isolation_forest.joblib")
META = Path(__file__).with_name("model_metadata.json")
FEATURES = ["temperature_c", "voltage_v", "current_ma", "vibration_rms"]

if not DATA.exists():
    raise SystemExit("Run: python machine_learning/generate_demo_data.py")

df = pd.read_csv(DATA)
# Train on the normal baseline only. The synthetic label is used only to
# separate demo baseline rows; real projects should curate known-normal data.
if "synthetic_label_for_demo_only" in df.columns:
    train_df = df[df["synthetic_label_for_demo_only"] == 0]
else:
    train_df = df

X = train_df[FEATURES].dropna()
if len(X) < 50:
    raise SystemExit("Need at least 50 complete baseline rows to train.")

model = IsolationForest(
    n_estimators=150,
    contamination=0.03,
    random_state=42
)
model.fit(X)
joblib.dump(model, MODEL)
META.write_text(json.dumps({"features": FEATURES, "training_rows": len(X)}, indent=2))
print(f"Saved model: {MODEL}")
print(f"Trained on {len(X)} baseline rows. This is a demo model, not a validated fault predictor.")
