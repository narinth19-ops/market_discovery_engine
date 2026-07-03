from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

OBSERVATION_PATH = Path("results/breakout_short_observations.csv")
OUTPUT_PATH = Path("results/candidate_stability_summary.csv")

if not OBSERVATION_PATH.exists():
    raise FileNotFoundError(OBSERVATION_PATH)

df = pd.read_csv(OBSERVATION_PATH)
df["entry_time"] = pd.to_datetime(df["timestamp"])

hour = df["entry_time"].dt.hour

df["session"] = "other"
df.loc[(hour >= 0) & (hour < 8), "session"] = "asia"
df.loc[(hour >= 8) & (hour < 13), "session"] = "london"
df.loc[(hour >= 13) & (hour < 22), "session"] = "new_york"

df["weekday"] = df["entry_time"].dt.day_name()
df["month"] = df["entry_time"].dt.to_period("M").astype(str)

candidates = [
    ("asia", "Monday"),
    ("london", "Thursday"),
    ("london", "Wednesday"),
]

rows = []

for session, weekday in candidates:
    candidate_df = df[
        (df["session"] == session)
        & (df["weekday"] == weekday)
    ]

    for month, group in candidate_df.groupby("month"):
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
                "candidate": f"{session}_{weekday}",
                "session": session,
                "weekday": weekday,
                "month": month,
                "count": len(group),
                "mean_r": r.mean(),
                "median_r": r.median(),
                "win_rate": (r > 0).mean(),
                "gross_profit": gross_profit,
                "gross_loss": gross_loss,
                "profit_factor": profit_factor,
            }
        )

summary = pd.DataFrame(rows)

summary.to_csv(OUTPUT_PATH, index=False)

print(summary.to_string(index=False))
print()
print(f"Saved to: {OUTPUT_PATH}")
