from __future__ import annotations

import pandas as pd


RULES = {
    "5min": "5min",
    "15min": "15min",
    "30min": "30min",
    "1h": "1h",
    "4h": "4h",
    "1d": "1D",
}


def resample_ohlc(df: pd.DataFrame, timeframe: str) -> pd.DataFrame:
    """
    Resample canonical OHLC dataframe.
    """

    if timeframe not in RULES:
        raise ValueError(f"Unsupported timeframe: {timeframe}")

    rule = RULES[timeframe]

    out = (
        df.set_index("timestamp")
        .resample(rule)
        .agg(
            {
                "open": "first",
                "high": "max",
                "low": "min",
                "close": "last",
                "volume": "sum",
                "symbol": "first",
                "source": "first",
            }
        )
    )

    out = out.dropna().reset_index()

    out["timeframe"] = timeframe

    return out[
        [
            "symbol",
            "timeframe",
            "timestamp",
            "open",
            "high",
            "low",
            "close",
            "volume",
            "source",
        ]
    ]
