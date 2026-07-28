from __future__ import annotations

import math
from pathlib import Path

import pandas as pd

from src.features.quantile_bucket import (
    QuantileBucketFeature,
)


_KEY_COLUMNS = (
    "parent_candidate",
    "test_year",
)
_BOUNDARY_COLUMNS = (
    "q1_atr",
    "q2_atr",
    "q1_range_compression",
    "q2_range_compression",
    "q1_parkinson_volatility",
    "q2_parkinson_volatility",
)
_BUCKETS = (
    (
        "atr",
        "atr_regime",
        "q1_atr",
        "q2_atr",
        ("low_atr", "mid_atr", "high_atr"),
    ),
    (
        "range_compression_ratio_20",
        "range_compression_regime",
        "q1_range_compression",
        "q2_range_compression",
        ("compressed", "normal", "expanded"),
    ),
    (
        "parkinson_volatility_20",
        "parkinson_volatility_regime",
        "q1_parkinson_volatility",
        "q2_parkinson_volatility",
        ("low", "normal", "high"),
    ),
)


class FrozenParentYearBoundaries:
    def __init__(self, artifact_path: str | Path) -> None:
        self.artifact_path = Path(artifact_path)
        frame = pd.read_csv(self.artifact_path)
        required = set(_KEY_COLUMNS + _BOUNDARY_COLUMNS)
        missing = required - set(frame.columns)
        if missing:
            raise ValueError(
                "frozen boundary artifact is missing columns: "
                f"{sorted(missing)}"
            )
        if frame.loc[:, list(_KEY_COLUMNS)].isna().any().any():
            raise ValueError(
                "frozen boundary artifact contains null keys"
            )
        if frame.duplicated(list(_KEY_COLUMNS)).any():
            raise ValueError(
                "frozen boundary artifact contains duplicate "
                "parent-year keys"
            )

        self._boundaries: dict[
            tuple[str, int],
            dict[str, float],
        ] = {}
        for row in frame.loc[
            :,
            list(_KEY_COLUMNS + _BOUNDARY_COLUMNS),
        ].itertuples(index=False):
            test_year = float(row.test_year)
            if (
                not math.isfinite(test_year)
                or not test_year.is_integer()
            ):
                raise ValueError(
                    "frozen boundary artifact contains "
                    "invalid test years"
                )
            boundaries = {
                column: float(getattr(row, column))
                for column in _BOUNDARY_COLUMNS
            }
            if not all(
                math.isfinite(value)
                for value in boundaries.values()
            ):
                raise ValueError(
                    "frozen boundary artifact contains "
                    "non-finite frozen boundaries"
                )
            self._boundaries[
                (str(row.parent_candidate), int(test_year))
            ] = boundaries

    def apply(
        self,
        *,
        parent_candidate: str,
        test_year: int,
        observations: pd.DataFrame,
    ) -> pd.DataFrame:
        key = (parent_candidate, test_year)
        try:
            boundaries = self._boundaries[key]
        except KeyError:
            raise KeyError(
                "frozen boundaries are missing for "
                f"parent={parent_candidate!r}, "
                f"test_year={test_year}"
            ) from None

        transformed = observations
        for (
            source_column,
            output_column,
            lower_column,
            upper_column,
            labels,
        ) in _BUCKETS:
            transformed = QuantileBucketFeature(
                source_column=source_column,
                output_column=output_column,
                boundaries=(
                    boundaries[lower_column],
                    boundaries[upper_column],
                ),
                labels=labels,
            ).transform(transformed)

        return transformed
