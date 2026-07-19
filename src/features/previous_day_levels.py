from __future__ import annotations

import pandas as pd

from src.features.base import Feature


def add_previous_day_levels(df: pd.DataFrame) -> pd.DataFrame:
    required_columns = {"high", "low", "close", "atr_14"}
    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    if not isinstance(df.index, pd.DatetimeIndex):
        raise ValueError("DataFrame index must be a DatetimeIndex")

    data = df.copy()

    daily_levels = data.resample("1D").agg(
        daily_high=("high", "max"),
        daily_low=("low", "min"),
    )

    daily_levels["previous_day_high"] = daily_levels["daily_high"].shift(1)
    daily_levels["previous_day_low"] = daily_levels["daily_low"].shift(1)

    previous_levels = daily_levels[
        ["previous_day_high", "previous_day_low"]
    ]

    data = data.join(previous_levels, on=data.index.normalize())

    data["distance_from_pdh_atr"] = (
        data["close"] - data["previous_day_high"]
    ) / data["atr_14"]

    data["distance_from_pdl_atr"] = (
        data["close"] - data["previous_day_low"]
    ) / data["atr_14"]

    data["pdh_distance_bucket"] = pd.cut(
        data["distance_from_pdh_atr"],
        bins=[float("-inf"), -0.5, 0.5, float("inf")],
        labels=["below", "near", "above"],
    ).astype(str)

    data["pdl_distance_bucket"] = pd.cut(
        data["distance_from_pdl_atr"],
        bins=[float("-inf"), -0.5, 0.5, float("inf")],
        labels=["below", "near", "above"],
    ).astype(str)

    return data



class PreviousDayLevelsFeature(Feature):
    @property
    def name(self) -> str:
        return "previous_day_levels"

    @property
    def inputs(self) -> list[str]:
        return ["high", "low", "close", "atr_14"]

    @property
    def outputs(self) -> list[str]:
        return [
            "previous_day_high",
            "previous_day_low",
            "distance_from_pdh_atr",
            "distance_from_pdl_atr",
            "pdh_distance_bucket",
            "pdl_distance_bucket",
        ]

    @property
    def description(self) -> str:
        return "Previous day high/low levels and ATR-normalized distances."

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        return add_previous_day_levels(df)
