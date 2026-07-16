from __future__ import annotations

import pandas as pd

from src.features.day_of_month import compute_day_of_month
from src.features.hour_bucket import compute_hour_bucket
from src.features.hour_of_day import compute_hour_of_day
from src.features.month import compute_month
from src.features.week_of_month import compute_week_of_month


LIQUIDITY_BUCKET_COLUMNS = (
    "previous_day_high_sweep_distance_bucket",
    "previous_day_low_sweep_distance_bucket",
    "previous_day_high_recovery_distance_bucket",
    "previous_day_low_recovery_distance_bucket",
)

LIQUIDITY_DISTANCE_COLUMNS = (
    "previous_day_high_sweep_distance",
    "previous_day_low_sweep_distance",
    "previous_day_high_recovery_distance",
    "previous_day_low_recovery_distance",
)

LIQUIDITY_REJECTION_COLUMNS = (
    "previous_day_high_rejection",
    "previous_day_low_rejection",
)


class ObservationFeatureExtractor:
    def transform(self, observations: pd.DataFrame) -> pd.DataFrame:
        result = observations.copy()

        if "timestamp" in result.columns:
            timestamps = result["timestamp"]

            hour_of_day = compute_hour_of_day(
                timestamps
            )
            day_of_month = compute_day_of_month(
                timestamps
            )

            result["hour_of_day"] = hour_of_day
            result["hour_bucket"] = compute_hour_bucket(
                timestamps,
                hour_of_day=hour_of_day,
            )
            result["day_of_month"] = day_of_month
            result["week_of_month"] = compute_week_of_month(
                timestamps,
                day_of_month=day_of_month,
            )
            result["month"] = compute_month(
                timestamps
            )

        if "event_metadata" not in result.columns:
            return result

        metadata = result["event_metadata"].apply(
            lambda value: value if isinstance(value, dict) else {}
        )

        metadata_frame = pd.DataFrame(metadata.tolist(), index=result.index)

        for column in metadata_frame.columns:
            if column not in result.columns:
                result[column] = metadata_frame[column]

        for column in LIQUIDITY_BUCKET_COLUMNS:
            if column not in result.columns:
                result[column] = "none"
            else:
                result[column] = result[column].fillna("none")

        for column in LIQUIDITY_DISTANCE_COLUMNS:
            if column not in result.columns:
                result[column] = pd.NA

        for column in LIQUIDITY_REJECTION_COLUMNS:
            if column not in result.columns:
                result[column] = False
            else:
                result[column] = result[column].fillna(False)

        return result
