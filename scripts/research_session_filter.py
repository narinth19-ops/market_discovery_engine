from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.research.signal_filters.session_filter_research import (
    add_session_column,
    summarize_by_session,
)

OBSERVATION_PATH = Path("results/breakout_short_observations.csv")
SUMMARY_PATH = Path("results/session_filter_summary.csv")

if not OBSERVATION_PATH.exists():
    raise FileNotFoundError(f"Missing observation file: {OBSERVATION_PATH}")

observations = pd.read_csv(OBSERVATION_PATH)

observations = observations.rename(
    columns={
        "timestamp": "entry_time",
        "outcome_value": "r",
    }
)

observations = add_session_column(
    observations,
    timestamp_col="entry_time",
)

summary = summarize_by_session(
    observations,
    r_col="r",
    session_col="session",
)

summary.to_csv(SUMMARY_PATH, index=False)

print(summary.to_string(index=False))
print()
print(f"Saved to: {SUMMARY_PATH}")
