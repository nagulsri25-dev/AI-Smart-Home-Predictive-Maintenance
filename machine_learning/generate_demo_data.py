"""Create SYNTHETIC example telemetry so the pipeline can be tested.
Replace this file's output with real sensor readings for meaningful results.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "demo_readings.csv"
rng = np.random.default_rng(7)
n_normal, n_unusual = 1200, 120

normal = pd.DataFrame({
    "temperature_c": rng.normal( thirty := 30.0, 1.5, n_normal),
    "voltage_v": rng.normal(12.0, 0.15, n_normal),
    "current_ma": rng.normal(220.0, 18.0, n_normal),
    "vibration_rms": np.abs(rng.normal(0.035, 0.012, n_normal)),
})
unusual = pd.DataFrame({
    "temperature_c": rng.normal(39.0, 3.0, n_unusual),
    "voltage_v": rng.normal(11.4, 0.45, n_unusual),
    "current_ma": rng.normal(330.0, 55.0, n_unusual),
    "vibration_rms": np.abs(rng.normal(0.16, 0.05, n_unusual)),
})
df = pd.concat([normal, unusual], ignore_index=True)
df["synthetic_label_for_demo_only"] = [0] * n_normal + [1] * n_unusual
OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)
print(f"Wrote {len(df)} synthetic rows to {OUT}")
