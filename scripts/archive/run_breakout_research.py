from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.research.signals.breakout_research import BreakoutSignalResearch

CSV_PATH = Path("data/unzipped/xauusd_2015/DAT_ASCII_XAUUSD_M1_2015.csv")

df = pd.read_csv(CSV_PATH, sep=";", header=None)

df.columns = ["timestamp", "open", "high", "low", "close", "volume"]
df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.set_index("timestamp")

print(f"rows: {len(df)}")
print(f"from: {df.index.min()}")
print(f"to: {df.index.max()}")

for horizon in [1, 5, 10, 20]:
    result = BreakoutSignalResearch(horizon=horizon).run(df)

    print("=" * 60)
    print(f"Horizon: {horizon}")
    print(f"sample_size: {result.sample_size}")
    print(f"mean: {result.mean}")
    print(f"median: {result.median}")
    print(f"std: {result.std}")
    print(f"win_rate: {result.win_rate}")
    print(f"statistic: {result.statistic}")
    print(f"p_value: {result.p_value}")
    print(f"significant: {result.significant}")
