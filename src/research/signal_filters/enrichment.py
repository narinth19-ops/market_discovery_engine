from __future__ import annotations

import pandas as pd


def enrich_observations(
    observations: pd.DataFrame,
    *,
    timestamp_column: str = "entry_time",
    atr_column: str = "atr",
) -> pd.DataFrame:
    enriched = observations.copy()

    if timestamp_column not in enriched.columns:
        raise KeyError(f"Missing timestamp column: {timestamp_column}")

    if atr_column not in enriched.columns:
        raise KeyError(f"Missing ATR column: {atr_column}")

    timestamp = pd.to_datetime(enriched[timestamp_column])
    hour = timestamp.dt.hour

    enriched["session"] = "other"
    enriched.loc[(hour >= 0) & (hour < 8), "session"] = "asia"
    enriched.loc[(hour >= 8) & (hour < 13), "session"] = "london"
    enriched.loc[(hour >= 13) & (hour < 22), "session"] = "new_york"

    enriched["weekday"] = timestamp.dt.day_name()

    q1 = enriched[atr_column].quantile(1 / 3)
    q2 = enriched[atr_column].quantile(2 / 3)

    enriched["atr_regime"] = enriched[atr_column].apply(
        lambda value: _atr_regime(value, q1, q2)
    )

    return enriched


def _atr_regime(value: float, q1: float, q2: float) -> str:
    if value <= q1:
        return "low_atr"

    if value >= q2:
        return "high_atr"

    return "mid_atr"
