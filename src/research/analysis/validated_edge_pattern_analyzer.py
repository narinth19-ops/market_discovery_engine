from __future__ import annotations

from collections import defaultdict
from itertools import combinations

import pandas as pd


class ValidatedEdgePatternAnalyzer:
    REQUIRED_COLUMNS = {
        "candidate",
        "selected",
        "historical_mean_r",
        "historical_mean_profit_factor",
        "stability_score",
        "effect_size",
    }

    OUTPUT_COLUMNS = [
        "pattern_size",
        "pattern",
        "validated_edges",
        "all_candidates",
        "validated_support",
        "candidate_support",
        "confidence",
        "lift",
        "mean_historical_r",
        "mean_historical_profit_factor",
        "mean_stability_score",
        "mean_effect_size",
    ]

    def __init__(
        self,
        max_pattern_size: int = 3,
    ) -> None:
        if max_pattern_size < 1:
            raise ValueError(
                "max_pattern_size must be at least 1"
            )

        self._max_pattern_size = max_pattern_size

    def analyze(
        self,
        selection_report: pd.DataFrame,
    ) -> pd.DataFrame:
        if selection_report.empty:
            raise ValueError(
                "selection report must not be empty"
            )

        missing_columns = (
            self.REQUIRED_COLUMNS
            - set(selection_report.columns)
        )

        if missing_columns:
            missing = ", ".join(
                sorted(missing_columns)
            )
            raise ValueError(
                "selection report is missing required columns: "
                f"{missing}"
            )

        frame = selection_report.copy()

        frame["selected"] = (
            frame["selected"]
            .fillna(False)
            .astype(bool)
        )

        frame["_canonical_candidate"] = (
            frame["candidate"].map(
                lambda candidate: "__".join(
                    self._parse_candidate(candidate)
                )
            )
        )

        frame = (
            frame.drop_duplicates(
                subset=["_canonical_candidate"],
                keep="first",
            )
            .reset_index(drop=True)
        )

        candidate_patterns = [
            self._candidate_patterns(candidate)
            for candidate in frame["candidate"]
        ]

        all_candidate_count = len(frame)
        validated_candidate_count = int(
            frame["selected"].sum()
        )
        base_validation_rate = (
            validated_candidate_count
            / all_candidate_count
        )

        all_counts: dict[
            tuple[str, ...],
            int,
        ] = defaultdict(int)

        validated_rows: dict[
            tuple[str, ...],
            list[int],
        ] = defaultdict(list)

        for row_index, patterns in enumerate(
            candidate_patterns
        ):
            is_selected = bool(
                frame.iloc[row_index]["selected"]
            )

            for pattern in patterns:
                all_counts[pattern] += 1

                if is_selected:
                    validated_rows[pattern].append(
                        row_index
                    )

        records: list[dict[str, object]] = []

        for pattern, selected_indexes in (
            validated_rows.items()
        ):
            selected_frame = frame.iloc[
                selected_indexes
            ]

            validated_edges = len(
                selected_indexes
            )
            all_candidates = all_counts[pattern]

            validated_support = (
                validated_edges
                / validated_candidate_count
            )
            candidate_support = (
                all_candidates
                / all_candidate_count
            )
            confidence = (
                validated_edges
                / all_candidates
            )
            lift = (
                confidence
                / base_validation_rate
            )

            records.append(
                {
                    "pattern_size": len(pattern),
                    "pattern": "__".join(pattern),
                    "validated_edges": (
                        validated_edges
                    ),
                    "all_candidates": (
                        all_candidates
                    ),
                    "validated_support": (
                        validated_support
                    ),
                    "candidate_support": (
                        candidate_support
                    ),
                    "confidence": confidence,
                    "lift": lift,
                    "mean_historical_r": (
                        selected_frame[
                            "historical_mean_r"
                        ].mean()
                    ),
                    (
                        "mean_historical_"
                        "profit_factor"
                    ): (
                        selected_frame[
                            (
                                "historical_mean_"
                                "profit_factor"
                            )
                        ].mean()
                    ),
                    "mean_stability_score": (
                        selected_frame[
                            "stability_score"
                        ].mean()
                    ),
                    "mean_effect_size": (
                        selected_frame[
                            "effect_size"
                        ].mean()
                    ),
                }
            )

        result = pd.DataFrame.from_records(
            records,
            columns=self.OUTPUT_COLUMNS,
        )

        if result.empty:
            return result

        return (
            result.sort_values(
                by=[
                    "pattern_size",
                    "validated_edges",
                    "lift",
                    "pattern",
                ],
                ascending=[
                    True,
                    False,
                    False,
                    True,
                ],
                kind="stable",
            )
            .reset_index(drop=True)
        )

    def _candidate_patterns(
        self,
        candidate: object,
    ) -> set[tuple[str, ...]]:
        dimensions = self._parse_candidate(
            candidate
        )

        max_size = min(
            len(dimensions),
            self._max_pattern_size,
        )

        patterns: set[tuple[str, ...]] = set()

        for pattern_size in range(
            1,
            max_size + 1,
        ):
            patterns.update(
                combinations(
                    dimensions,
                    pattern_size,
                )
            )

        return patterns

    @staticmethod
    def _parse_candidate(
        candidate: object,
    ) -> tuple[str, ...]:
        if not isinstance(candidate, str):
            raise ValueError(
                "candidate values must be strings"
            )

        dimensions = tuple(
            sorted(
                {
                    component.strip()
                    for component in (
                        candidate.split("__")
                    )
                    if component.strip()
                }
            )
        )

        if not dimensions:
            raise ValueError(
                "candidate values must not be empty"
            )

        return dimensions
