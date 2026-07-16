import pandas as pd
from pandas.api.types import is_datetime64_any_dtype


def compute_hour_of_day(
    timestamps: pd.Series,
) -> pd.Series:
    if not is_datetime64_any_dtype(timestamps.dtype):
        raise TypeError(
            "timestamps must have a datetime dtype"
        )

    result = timestamps.dt.hour

    if result.isna().any():
        result = result.astype("Int64")
    else:
        result = result.astype("int64")

    result.name = "hour_of_day"

    return result
