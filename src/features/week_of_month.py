import pandas as pd

from src.features.day_of_month import compute_day_of_month


def compute_week_of_month(
    timestamps: pd.Series,
    *,
    day_of_month: pd.Series | None = None,
) -> pd.Series:
    if day_of_month is None:
        day_of_month = compute_day_of_month(timestamps)

    result = ((day_of_month - 1) // 7) + 1
    result.name = "week_of_month"

    return result
