from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

OBSERVATION_PATH = Path("results/breakout_short_observations.csv")
OUTPUT_PATH = Path("results/weekday_filter_summary.csv")

if not OBSERVATION_PATH.exists():
    raise FileNotFoundError(OBSERVATION_PATH)

df = pd.read_csv(OBSERVATION_PATH)

df["entry_time"] = pd.to_datetime(df["timestamp"])
df["weekday"] = df["entry_time"].dt.day_name()

results = []

for weekday, group in df.groupby("weekday"):

    r = group["outcome_value"]

    wins = r[r > 0]
    losses = r[r < 0]

    profit_factor = (
        wins.sum() / abs(losses.sum())
        if abs(losses.sum()) > 0
        else None
    )

    results.append(
        {
            "weekday": weekday,
            "count": len(group),
            "mean_r": r.mean(),
            "median_r": r.median(),
            "win_rate": (r > 0).mean(),
            "gross_profit": wins.sum(),
            "gross_loss": abs(losses.sum()),
            "profit_factor": profit_factor,
        }
    )

summary = (
    pd.DataFrame(results)
    .sort_values("profit_factor", ascending=False)
)

summary.to_csv(OUTPUT_PATH, index=False)

print(summary.to_string(index=False))

print()
print(f"Saved to: {OUTPUT_PATH}")
