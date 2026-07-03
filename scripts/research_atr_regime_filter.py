from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import ast
import pandas as pd

OBSERVATION_PATH = Path("results/breakout_short_observations.csv")
OUTPUT_PATH = Path("results/atr_regime_filter_summary.csv")

if not OBSERVATION_PATH.exists():
    raise FileNotFoundError(OBSERVATION_PATH)

df = pd.read_csv(OBSERVATION_PATH)
df["entry_time"] = pd.to_datetime(df["timestamp"])

def extract_atr(metadata: str) -> float | None:
    try:
        parsed = ast.literal_eval(metadata)
    except (ValueError, SyntaxError):
        return None

    if not isinstance(parsed, dict):
        return None

    return parsed.get("atr")

df["atr"] = df["outcome_metadata"].apply(extract_atr)
df = df.dropna(subset=["atr"])

df["atr_regime"] = pd.qcut(
    df["atr"],
    q=3,
    labels=["low_atr", "mid_atr", "high_atr"],
    duplicates="drop",
)

rows = []

for regime, group in df.groupby("atr_regime", observed=True):
    r = group["outcome_value"]

    wins = r[r > 0]
    losses = r[r < 0]

    gross_profit = wins.sum()
    gross_loss = abs(losses.sum())

    profit_factor = (
        gross_profit / gross_loss
        if gross_loss > 0
        else None
    )

    rows.append(
        {
            "atr_regime": regime,
            "count": len(group),
            "mean_r": r.mean(),
            "median_r": r.median(),
            "win_rate": (r > 0).mean(),
            "gross_profit": gross_profit,
            "gross_loss": gross_loss,
            "profit_factor": profit_factor,
        }
    )

summary = (
    pd.DataFrame(rows)
    .sort_values("profit_factor", ascending=False)
)

summary.to_csv(OUTPUT_PATH, index=False)

print(summary.to_string(index=False))
print()
print(f"Saved to: {OUTPUT_PATH}")
