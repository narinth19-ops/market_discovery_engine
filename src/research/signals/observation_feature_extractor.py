from __future__ import annotations

import pandas as pd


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


class ObservationFeatureExtractor:
    def transform(self, observations: pd.DataFrame) -> pd.DataFrame:
        result = observations.copy()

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

        return result
