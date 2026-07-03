from __future__ import annotations

import pandas as pd


ASIA_START = 0
ASIA_END = 8

LONDON_START = 8
LONDON_END = 16

NEWYORK_START = 16
NEWYORK_END = 24


def get_session(hour: int) -> str:
    """
    Convert hour (0-23) into trading session.
    """

    if ASIA_START <= hour < ASIA_END:
        return "asia"

    if LONDON_START <= hour < LONDON_END:
        return "london"

    if NEWYORK_START <= hour < NEWYORK_END:
        return "new_york"

    return "other"


def assign_session(
    df: pd.DataFrame,
    timestamp_column: str = "timestamp",
) -> pd.DataFrame:
    """
    Add 'session' column from timestamp.
    """

    out = df.copy()

    out[timestamp_column] = pd.to_datetime(out[timestamp_column])

    out["hour"] = out[timestamp_column].dt.hour

    out["session"] = out["hour"].apply(get_session)

    return out
