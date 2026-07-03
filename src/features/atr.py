from __future__ import annotations

import pandas as pd

from src.features.true_range import add_true_range


def add_atr(
    df: pd.DataFrame,
    period: int = 14,
) -> pd.DataFrame:
    """
    Add Average True Range (ATR).
    """

    out = add_true_range(df)

    out[f"atr_{period}"] = (
        out["true_range"]
        .rolling(period)
        .mean()
    )

    return out
