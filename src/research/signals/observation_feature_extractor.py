from __future__ import annotations

import pandas as pd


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

        return result
