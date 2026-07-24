from __future__ import annotations

import pandas as pd

from src.research.analysis.pattern_identity_normalizer import (
    PatternIdentityNormalizer,
)


class PatternDominanceAnalyzer:
    REQUIRED_COLUMNS = {
        "pattern_rank",
        "pattern_size",
        "pattern",
        "validated_edges",
        "all_candidates",
        "posterior_confidence",
        "posterior_lift",
        "support_reliability",
        "pattern_score",
    }

    OUTPUT_COLUMNS = [
        "parent_pattern",
        "parent_pattern_size",
        "parent_pattern_rank",
        "child_pattern",
        "child_pattern_size",
        "child_pattern_rank",
        "added_dimensions",
        "validated_edges",
        "all_candidates",
        "posterior_confidence",
        "parent_posterior_confidence",
        "incremental_confidence_gain",
        "posterior_lift",
        "parent_posterior_lift",
        "incremental_lift_gain",
        "support_reliability",
        "pattern_score",
        "parent_pattern_score",
        "incremental_pattern_score_gain",
    ]

    def __init__(
        self,
        *,
        base_filters=None,
    ) -> None:
        self._identity_normalizer = (
            PatternIdentityNormalizer(
                base_filters=base_filters,
            )
        )

    def analyze(
        self,
        pattern_ranking: pd.DataFrame,
    ) -> pd.DataFrame:
        if pattern_ranking.empty:
            raise ValueError(
                "pattern ranking must not be empty"
            )

        missing_columns = (
            self.REQUIRED_COLUMNS
            - set(pattern_ranking.columns)
        )

        if missing_columns:
            missing = ", ".join(
                sorted(missing_columns)
            )
            raise ValueError(
                "pattern ranking is missing required columns: "
                f"{missing}"
            )

        frame = pattern_ranking.copy()

        frame["pattern"] = frame[
            "pattern"
        ].map(
            self._identity_normalizer.normalize
        )

        frame = frame.loc[
            frame["pattern"].notna()
        ].copy()

        frame = (
            frame.sort_values(
                by=[
                    "pattern_rank",
                    "pattern",
                ],
                ascending=[
                    True,
                    True,
                ],
                kind="stable",
            )
            .drop_duplicates(
                subset=["pattern"],
                keep="first",
            )
            .reset_index(drop=True)
        )

        frame["_components"] = frame[
            "pattern"
        ].map(
            self._parse_pattern
        )

        frame["pattern_size"] = frame[
            "_components"
        ].map(len)

        rows_by_components = {
            row["_components"]: row
            for _, row in frame.iterrows()
        }

        records: list[dict[str, object]] = []

        for _, child in frame.iterrows():
            child_components = child[
                "_components"
            ]

            if len(child_components) <= 1:
                continue

            parent_size = (
                len(child_components) - 1
            )

            candidate_parents = [
                parent
                for components, parent in (
                    rows_by_components.items()
                )
                if (
                    len(components)
                    == parent_size
                    and set(components).issubset(
                        child_components
                    )
                )
            ]

            if not candidate_parents:
                continue

            for parent in sorted(
                candidate_parents,
                key=lambda row: (
                    int(row["pattern_rank"]),
                    str(row["pattern"]),
                ),
            ):
                parent_components = parent[
                    "_components"
                ]

                added_dimensions = tuple(
                    sorted(
                        set(child_components)
                        - set(parent_components)
                    )
                )

                records.append(
                    {
                        "parent_pattern": parent[
                            "pattern"
                        ],
                        "parent_pattern_size": parent[
                            "pattern_size"
                        ],
                        "parent_pattern_rank": parent[
                            "pattern_rank"
                        ],
                        "child_pattern": child[
                            "pattern"
                        ],
                        "child_pattern_size": child[
                            "pattern_size"
                        ],
                        "child_pattern_rank": child[
                            "pattern_rank"
                        ],
                        "added_dimensions": "__".join(
                            added_dimensions
                        ),
                        "validated_edges": child[
                            "validated_edges"
                        ],
                        "all_candidates": child[
                            "all_candidates"
                        ],
                        "posterior_confidence": child[
                            "posterior_confidence"
                        ],
                        "parent_posterior_confidence": (
                            parent[
                                "posterior_confidence"
                            ]
                        ),
                        "incremental_confidence_gain": (
                            child[
                                "posterior_confidence"
                            ]
                            - parent[
                                "posterior_confidence"
                            ]
                        ),
                        "posterior_lift": child[
                            "posterior_lift"
                        ],
                        "parent_posterior_lift": parent[
                            "posterior_lift"
                        ],
                        "incremental_lift_gain": (
                            child[
                                "posterior_lift"
                            ]
                            - parent[
                                "posterior_lift"
                            ]
                        ),
                        "support_reliability": child[
                            "support_reliability"
                        ],
                        "pattern_score": child[
                            "pattern_score"
                        ],
                        "parent_pattern_score": parent[
                            "pattern_score"
                        ],
                        "incremental_pattern_score_gain": (
                            child[
                                "pattern_score"
                            ]
                            - parent[
                                "pattern_score"
                            ]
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
                    "child_pattern_size",
                    "child_pattern_rank",
                    "child_pattern",
                ],
                ascending=[
                    True,
                    True,
                    True,
                ],
                kind="stable",
            )
            .reset_index(drop=True)
        )

    @staticmethod
    def _parse_pattern(
        pattern: object,
    ) -> tuple[str, ...]:
        return PatternIdentityNormalizer.parse(
            pattern
        )
