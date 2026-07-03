from pathlib import Path
import sys
import ast

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.features.atr import add_atr
from src.research.signals.breakout import BreakoutSignalGenerator
from src.research.signals.observation_builder import SignalObservationBuilder
from src.research.signals.pipeline import SignalPipeline
from src.research.signals.triple_barrier import TripleBarrierOutcomeGenerator

DATA_ROOT = Path("data/unzipped")
RESULTS_DIR = Path("results")
OUTPUT_PATH = RESULTS_DIR / "multi_year_walk_forward_summary.csv"
COMBINED_OBS_PATH = RESULTS_DIR / "breakout_short_observations_multi_year.csv"

RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def load_year_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, sep=";", header=None)
    df.columns = ["timestamp", "open", "high", "low", "close", "volume"]
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.set_index("timestamp")
    df = add_atr(df, period=14)
    df["atr"] = df["atr_14"]
    return df


def extract_atr(metadata: str) -> float | None:
    try:
        parsed = ast.literal_eval(metadata)
    except (ValueError, SyntaxError):
        return None

    if isinstance(parsed, dict):
        return parsed.get("atr")

    return None


def summarize(group: pd.DataFrame) -> dict:
    r = group["outcome_value"]

    wins = r[r > 0]
    losses = r[r < 0]

    gross_profit = wins.sum()
    gross_loss = abs(losses.sum())

    return {
        "count": len(group),
        "mean_r": r.mean() if len(group) else None,
        "median_r": r.median() if len(group) else None,
        "win_rate": (r > 0).mean() if len(group) else None,
        "gross_profit": gross_profit,
        "gross_loss": gross_loss,
        "profit_factor": gross_profit / gross_loss if gross_loss > 0 else None,
    }


csv_files = sorted(DATA_ROOT.glob("xauusd_*/DAT_ASCII_XAUUSD_M1_*.csv"))

if not csv_files:
    raise FileNotFoundError(
        "No yearly XAUUSD CSV files found under data/unzipped/xauusd_*/"
    )

all_observations = []

for csv_path in csv_files:
    year = csv_path.stem.split("_")[-1]
    print(f"Generating observations for {year}: {csv_path}")

    df = load_year_csv(csv_path)

    pipeline = SignalPipeline(
        signal_generator=BreakoutSignalGenerator(),
        forward_outcome_generator=TripleBarrierOutcomeGenerator(
            tp_multiple=1.0,
            sl_multiple=1.0,
            max_holding=10,
            trade_direction=-1,
        ),
        observation_builder=SignalObservationBuilder(),
    )

    observations = pipeline.run(df).to_frame()
    observations["year"] = int(year)

    all_observations.append(observations)

combined = pd.concat(all_observations, ignore_index=True)

combined["entry_time"] = pd.to_datetime(combined["timestamp"])
combined["month"] = combined["entry_time"].dt.to_period("M").astype(str)
combined["weekday"] = combined["entry_time"].dt.day_name()

hour = combined["entry_time"].dt.hour

combined["session"] = "other"
combined.loc[(hour >= 0) & (hour < 8), "session"] = "asia"
combined.loc[(hour >= 8) & (hour < 13), "session"] = "london"
combined.loc[(hour >= 13) & (hour < 22), "session"] = "new_york"

combined["atr"] = combined["outcome_metadata"].apply(extract_atr)
combined = combined.dropna(subset=["atr"])

combined.to_csv(COMBINED_OBS_PATH, index=False)

years = sorted(combined["year"].unique())

if len(years) < 2:
    print()
    print("Only one year of data found.")
    print("Need at least 2 years for real walk-forward validation.")
    print(f"Saved combined observations to: {COMBINED_OBS_PATH}")
    sys.exit(0)

rows = []

for test_year in years[1:]:
    train = combined[combined["year"] < test_year].copy()
    test = combined[combined["year"] == test_year].copy()

    q1 = train["atr"].quantile(1 / 3)
    q2 = train["atr"].quantile(2 / 3)

    def atr_regime(value: float) -> str:
        if value <= q1:
            return "low_atr"
        if value <= q2:
            return "mid_atr"
        return "high_atr"

    test["atr_regime"] = test["atr"].apply(atr_regime)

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
        result = summarize(group)
        result["candidate"] = name
        result["train_years"] = f"{years[0]}-{test_year - 1}"
        result["test_year"] = test_year
        result["q1_atr"] = q1
        result["q2_atr"] = q2
        rows.append(result)

summary = pd.DataFrame(rows)
summary.to_csv(OUTPUT_PATH, index=False)

print(summary.to_string(index=False))
print()
print(f"Saved summary to: {OUTPUT_PATH}")
print(f"Saved combined observations to: {COMBINED_OBS_PATH}")
