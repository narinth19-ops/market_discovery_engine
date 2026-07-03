from __future__ import annotations

import pandas as pd


def volatility_ratio(
    atr_fast: pd.Series,
    atr_slow: pd.Series,
) -> pd.Series:
    return atr_fast / atr_slow
