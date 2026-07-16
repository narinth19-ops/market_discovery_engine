import pandas as pd
from pandas.api.types import is_datetime64_any_dtype


def compute_day_of_month(
    timestamps: pd.Series,
) -> pd.Series:
    if not is_datetime64_any_dtype(timestamps.dtype):
        raise TypeError(
            "timestamps must have a datetime dtype"
        )

    result = timestamps.dt.day

    if result.isna().any():
        result = result.astype("Int64")
    else:
        result = result.astype("int64")

    result.name = "day_of_month"

    return result
