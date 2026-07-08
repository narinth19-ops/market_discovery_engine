from __future__ import annotations

import pandas as pd


def add_breakout_distance(df: pd.DataFrame) -> pd.DataFrame:
    required = {"high", "close", "atr_14"}

    missing = required - set(df.columns)

    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    data = df.copy()

    previous_high = data["high"].shift(1)

    data["breakout_distance_atr"] = (
        data["close"] - previous_high
    ) / data["atr_14"]

    return data
