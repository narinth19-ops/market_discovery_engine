from __future__ import annotations

import pandas as pd


CANONICAL_COLUMNS = [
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


def canonicalize_histdata(
    df: pd.DataFrame,
    symbol: str,
    timeframe: str,
    source: str = "histdata",
) -> pd.DataFrame:
    """
    Convert raw HistData DataFrame into canonical OHLCV format.
    """

    out = df.copy()

    out["timestamp"] = pd.to_datetime(
        out["datetime"],
        format="%Y%m%d %H%M%S",
        utc=True,
    )

    out["symbol"] = symbol
    out["timeframe"] = timeframe
    out["source"] = source

    for col in ["open", "high", "low", "close", "volume"]:
        out[col] = pd.to_numeric(out[col], errors="coerce")

    out = out[CANONICAL_COLUMNS]
    out = out.sort_values("timestamp").reset_index(drop=True)

    return out
