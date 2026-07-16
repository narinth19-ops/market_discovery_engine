import pandas as pd

from src.features.hour_of_day import compute_hour_of_day


def compute_hour_bucket(
    timestamps: pd.Series,
    *,
    hour_of_day: pd.Series | None = None,
) -> pd.Series:
    if hour_of_day is None:
        hour_of_day = compute_hour_of_day(timestamps)

    result = hour_of_day // 4
    result.name = "hour_bucket"

    return result
