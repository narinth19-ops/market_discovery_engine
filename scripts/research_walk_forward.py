from pathlib import Path
import sys
import ast

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

OBSERVATION_PATH = Path("results/breakout_short_observations.csv")
OUTPUT_PATH = Path("results/walk_forward_summary.csv")

if not OBSERVATION_PATH.exists():
    raise FileNotFoundError(OBSERVATION_PATH)

df = pd.read_csv(OBSERVATION_PATH)
df["entry_time"] = pd.to_datetime(df["timestamp"])
df["month"] = df["entry_time"].dt.to_period("M").astype(str)

hour = df["entry_time"].dt.hour

df["session"] = "other"
df.loc[(hour >= 0) & (hour < 8), "session"] = "asia"
df.loc[(hour >= 8) & (hour < 13), "session"] = "london"
df.loc[(hour >= 13) & (hour < 22), "session"] = "new_york"

df["weekday"] = df["entry_time"].dt.day_name()


def extract_atr(metadata: str) -> float | None:
    try:
        parsed = ast.literal_eval(metadata)
    except (ValueError, SyntaxError):
        return None

    if not isinstance(parsed, dict):
        return None

    return parsed.get("atr")


def summarize(name: str, group: pd.DataFrame) -> dict:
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

    return {
        "candidate": name,
        "count": len(group),
        "mean_r": r.mean() if len(group) else None,
        "median_r": r.median() if len(group) else None,
        "win_rate": (r > 0).mean() if len(group) else None,
        "gross_profit": gross_profit,
        "gross_loss": gross_loss,
        "profit_factor": profit_factor,
    }


df["atr"] = df["outcome_metadata"].apply(extract_atr)
df = df.dropna(subset=["atr"])

months = sorted(df["month"].unique())

rows = []

for test_month in months[3:]:
    train = df[df["month"] < test_month].copy()
    test = df[df["month"] == test_month].copy()

    q1 = train["atr"].quantile(1 / 3)
    q2 = train["atr"].quantile(2 / 3)

    def regime(value: float) -> str:
        if value <= q1:
            return "low_atr"
        if value <= q2:
            return "mid_atr"
        return "high_atr"

    test["atr_regime"] = test["atr"].apply(regime)

    base = test[
        (test["session"] == "asia")
        & (test["weekday"] == "Monday")
    ]

    candidates = {
        "asia_monday_all_atr": base,
        "asia_monday_mid_atr": base[base["atr_regime"] == "mid_atr"],
        "asia_monday_high_atr": base[base["atr_regime"] == "high_atr"],
        "asia_monday_mid_or_high_atr": base[
            base["atr_regime"].isin(["mid_atr", "high_atr"])
        ],
    }

    for name, group in candidates.items():
        result = summarize(name, group)
        result["train_start"] = train["month"].min()
        result["train_end"] = train["month"].max()
        result["test_month"] = test_month
        result["q1_atr"] = q1
        result["q2_atr"] = q2
        rows.append(result)

summary = pd.DataFrame(rows)

summary = summary[
    [
        "candidate",
        "train_start",
        "train_end",
        "test_month",
        "count",
        "mean_r",
        "median_r",
        "win_rate",
        "gross_profit",
        "gross_loss",
        "profit_factor",
        "q1_atr",
        "q2_atr",
    ]
]

summary.to_csv(OUTPUT_PATH, index=False)

print(summary.to_string(index=False))
print()
print(f"Saved to: {OUTPUT_PATH}")
