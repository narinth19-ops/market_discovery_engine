from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.research.signals.atr_regime_research import ATRRegimeResearch

CSV = "data/unzipped/xauusd_2015/DAT_ASCII_XAUUSD_M1_2015.csv"

df = pd.read_csv(CSV, sep=";", header=None)

df.columns = [
    "timestamp",
    "open",
    "high",
    "low",
    "close",
    "volume",
]

df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.set_index("timestamp")

research = ATRRegimeResearch(
    tp=1.0,
    sl=1.0,
    holding=10,
)

result = research.run(df)

print()

for regime, metrics in result.items():
    print("=" * 60)
    print(regime.upper())

    for k, v in metrics.items():
        print(f"{k}: {v}")
