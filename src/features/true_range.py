from __future__ import annotations

import pandas as pd


def add_true_range(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add True Range feature.

    TR = max(
        high-low,
        abs(high-prev_close),
        abs(low-prev_close)
    )
    """

    out = df.copy()

    prev_close = out["close"].shift(1)

    tr1 = out["high"] - out["low"]
    tr2 = (out["high"] - prev_close).abs()
    tr3 = (out["low"] - prev_close).abs()

    out["true_range"] = pd.concat(
        [tr1, tr2, tr3],
        axis=1,
    ).max(axis=1)

    return out
