from __future__ import annotations

import math
import pandas as pd

from src.research.analysis.pattern_identity_normalizer import (
    PatternIdentityNormalizer,
)


class CanonicalPatternRobustnessAnalyzer:
    CANONICAL_REQUIRED_COLUMNS = {
        "canonical_rank",
        "pattern",
    }

    REGISTRY_REQUIRED_COLUMNS = {
        "edge_id",
        "candidate",
        "historical_mean_r",
        "forward_mean_r",
    }

    ROBUSTNESS_REQUIRED_COLUMNS = {
        "edge_id",
        "candidate",
        "composite_robustness_score",
    }

    OUTPUT_COLUMNS = [
        "canonical_rank",
        "pattern",
        "edge_count",
        "mean_robustness_score",
        "median_robustness_score",
        "min_robustness_score",
        "max_robustness_score",
        "robustness_std",
        "mean_historical_r",
        "mean_forward_r",
    ]

    def analyze(
        self,
        *,
        canonical_patterns: pd.DataFrame,
        registry: pd.DataFrame,
        robustness: pd.DataFrame,
        base_filters: dict[str, object] | None = None,
    ) -> pd.DataFrame:
        self._validate_columns(
            canonical_patterns,
            self.CANONICAL_REQUIRED_COLUMNS,
            "canonical patterns",
        )

        self._validate_columns(
            registry,
            self.REGISTRY_REQUIRED_COLUMNS,
            "registry",
        )

        self._validate_columns(
            robustness,
            self.ROBUSTNESS_REQUIRED_COLUMNS,
            "robustness",
        )

        normalizer = PatternIdentityNormalizer(
            base_filters=base_filters,
        )

        patterns = canonical_patterns.copy()

        patterns["pattern"] = patterns[
            "pattern"
        ].map(
            normalizer.normalize
        )

        patterns = patterns.dropna(
            subset=["pattern"]
        )

        registry_frame = registry.copy()

        registry_frame["pattern"] = registry_frame[
            "candidate"
        ].map(
            normalizer.normalize
        )

        registry_frame = registry_frame.dropna(
            subset=["pattern"]
        )

        robustness_frame = robustness.copy()

        merged = (
            registry_frame.merge(
                robustness_frame[
                    [
                        "edge_id",
                        "composite_robustness_score",
                    ]
                ],
                on="edge_id",
                how="inner",
                validate="one_to_one",
            )
        )

        joined = patterns.merge(
            merged,
            on="pattern",
            how="left",
            validate="one_to_many",
        )

        result = (
            joined.dropna(
                subset=[
                    "composite_robustness_score",
                ]
            )
            .groupby(
                [
                    "canonical_rank",
                    "pattern",
                ],
                as_index=False,
            )
            .agg(
                edge_count=(
                    "edge_id",
                    "nunique",
                ),
                mean_robustness_score=(
                    "composite_robustness_score",
                    "mean",
                ),
                median_robustness_score=(
                    "composite_robustness_score",
                    "median",
                ),
                min_robustness_score=(
                    "composite_robustness_score",
                    "min",
                ),
                max_robustness_score=(
                    "composite_robustness_score",
                    "max",
                ),
                robustness_std=(
                    "composite_robustness_score",
                    "std",
                ),
                mean_historical_r=(
                    "historical_mean_r",
                    "mean",
                ),
                mean_forward_r=(
                    "forward_mean_r",
                    "mean",
                ),
            )
        )

        return result.loc[
            :,
            self.OUTPUT_COLUMNS,
        ]

    @staticmethod
    def _validate_columns(
        frame: pd.DataFrame,
        required: set[str],
        name: str,
    ) -> None:
        missing = required - set(
            frame.columns
        )

        if missing:
            raise ValueError(
                f"{name} missing required columns: "
                f"{sorted(missing)}"
            )

        numeric_columns = [
            column
            for column in frame.columns
            if column in {
                "historical_mean_r",
                "forward_mean_r",
                "composite_robustness_score",
            }
        ]

        for column in numeric_columns:
            values = pd.to_numeric(
                frame[column],
                errors="coerce",
            )

            if values.isna().any():
                raise ValueError(
                    f"{column} must contain finite values"
                )

            if not values.map(
                math.isfinite
            ).all():
                raise ValueError(
                    f"{column} must contain finite values"
                )
