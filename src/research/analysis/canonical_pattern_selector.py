from __future__ import annotations

import pandas as pd

from src.research.analysis.pattern_identity_normalizer import (
    PatternIdentityNormalizer,
)


class CanonicalPatternSelector:
    RANKING_REQUIRED_COLUMNS = {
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

    DOMINANCE_REQUIRED_COLUMNS = {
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
    }

    OUTPUT_COLUMNS = [
        "canonical_rank",
        "pattern_rank",
        "pattern_size",
        "pattern",
        "selection_reason",
        "parent_pattern",
        "added_dimensions",
        "validated_edges",
        "all_candidates",
        "posterior_confidence",
        "posterior_lift",
        "support_reliability",
        "pattern_score",
        "incremental_confidence_gain",
        "incremental_lift_gain",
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

    def select(
        self,
        *,
        pattern_ranking: pd.DataFrame,
        pattern_dominance: pd.DataFrame,
    ) -> pd.DataFrame:
        if pattern_ranking.empty:
            raise ValueError(
                "pattern ranking must not be empty"
            )

        self._validate_columns(
            frame=pattern_ranking,
            required=self.RANKING_REQUIRED_COLUMNS,
            frame_name="pattern ranking",
        )

        self._validate_columns(
            frame=pattern_dominance,
            required=self.DOMINANCE_REQUIRED_COLUMNS,
            frame_name="pattern dominance",
        )

        ranking = pattern_ranking.copy()

        ranking["pattern"] = ranking[
            "pattern"
        ].map(
            self._canonicalize_pattern
        )

        ranking = ranking.loc[
            ranking["pattern"].notna()
        ].copy()

        ranking = (
            ranking.sort_values(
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

        ranking["pattern_size"] = ranking[
            "pattern"
        ].map(
            lambda pattern: len(
                pattern.split("__")
            )
        )

        dominance = pattern_dominance.copy()

        dominance["parent_pattern"] = dominance[
            "parent_pattern"
        ].map(
            self._canonicalize_pattern
        )

        dominance["child_pattern"] = dominance[
            "child_pattern"
        ].map(
            self._canonicalize_pattern
        )

        dominance = dominance.loc[
            dominance["parent_pattern"].notna()
            & dominance["child_pattern"].notna()
            & dominance["parent_pattern"].ne(
                dominance["child_pattern"]
            )
        ].copy()

        if dominance.empty:
            dominance_by_child = pd.DataFrame(
                columns=dominance.columns
            ).set_index(
                pd.Index(
                    [],
                    name="child_pattern",
                )
            )
        else:
            dominance["parent_pattern_size"] = dominance[
                "parent_pattern"
            ].map(
                lambda pattern: len(
                    pattern.split("__")
                )
            )

            dominance["child_pattern_size"] = dominance[
                "child_pattern"
            ].map(
                lambda pattern: len(
                    pattern.split("__")
                )
            )

            dominance["added_dimensions"] = [
                "__".join(
                    sorted(
                        set(
                            child_pattern.split(
                                "__"
                            )
                        )
                        - set(
                            parent_pattern.split(
                                "__"
                            )
                        )
                    )
                )
                for parent_pattern, child_pattern in zip(
                    dominance["parent_pattern"],
                    dominance["child_pattern"],
                    strict=True,
                )
            ]

            dominance_by_child = (
                dominance.sort_values(
                    by=[
                        "child_pattern_rank",
                        "incremental_confidence_gain",
                        "incremental_lift_gain",
                        "parent_pattern_rank",
                        "parent_pattern",
                    ],
                    ascending=[
                        True,
                        True,
                        True,
                        True,
                        True,
                    ],
                    kind="stable",
                )
                .set_index("child_pattern")
            )

        records: list[dict[str, object]] = []

        for _, row in ranking.iterrows():
            pattern = row["pattern"]

            if pattern not in dominance_by_child.index:
                if int(row["pattern_size"]) == 1:
                    records.append(
                        self._build_record(
                            ranking_row=row,
                            selection_reason=(
                                "root_pattern"
                            ),
                        )
                    )
                continue

            dominance_rows = dominance_by_child.loc[
                [pattern]
            ]

            primary_metrics_improve = (
                dominance_rows[
                    "incremental_confidence_gain"
                ].gt(0.0).all()
                and dominance_rows[
                    "incremental_lift_gain"
                ].gt(0.0).all()
            )

            if not primary_metrics_improve:
                continue

            limiting_parent = dominance_rows.iloc[0]

            records.append(
                self._build_record(
                    ranking_row=row,
                    selection_reason=(
                        "incremental_improvement"
                    ),
                    dominance_row=limiting_parent,
                )
            )

        result = pd.DataFrame.from_records(
            records
        )

        result = (
            result.sort_values(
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
            .reset_index(drop=True)
        )

        result.insert(
            0,
            "canonical_rank",
            range(
                1,
                len(result) + 1,
            ),
        )

        return result.loc[
            :,
            self.OUTPUT_COLUMNS,
        ]

    @staticmethod
    def _build_record(
        *,
        ranking_row: pd.Series,
        selection_reason: str,
        dominance_row: pd.Series | None = None,
    ) -> dict[str, object]:
        record = {
            "pattern_rank": ranking_row[
                "pattern_rank"
            ],
            "pattern_size": ranking_row[
                "pattern_size"
            ],
            "pattern": ranking_row[
                "pattern"
            ],
            "selection_reason": selection_reason,
            "parent_pattern": pd.NA,
            "added_dimensions": pd.NA,
            "validated_edges": ranking_row[
                "validated_edges"
            ],
            "all_candidates": ranking_row[
                "all_candidates"
            ],
            "posterior_confidence": ranking_row[
                "posterior_confidence"
            ],
            "posterior_lift": ranking_row[
                "posterior_lift"
            ],
            "support_reliability": ranking_row[
                "support_reliability"
            ],
            "pattern_score": ranking_row[
                "pattern_score"
            ],
            "incremental_confidence_gain": pd.NA,
            "incremental_lift_gain": pd.NA,
            "incremental_pattern_score_gain": pd.NA,
        }

        if dominance_row is None:
            return record

        record.update(
            {
                "parent_pattern": dominance_row[
                    "parent_pattern"
                ],
                "added_dimensions": dominance_row[
                    "added_dimensions"
                ],
                "incremental_confidence_gain": (
                    dominance_row[
                        "incremental_confidence_gain"
                    ]
                ),
                "incremental_lift_gain": (
                    dominance_row[
                        "incremental_lift_gain"
                    ]
                ),
                "incremental_pattern_score_gain": (
                    dominance_row[
                        "incremental_pattern_score_gain"
                    ]
                ),
            }
        )

        return record

    def _canonicalize_pattern(
        self,
        pattern: object,
    ) -> str | None:
        return self._identity_normalizer.normalize(
            pattern
        )

    @staticmethod
    def _validate_columns(
        *,
        frame: pd.DataFrame,
        required: set[str],
        frame_name: str,
    ) -> None:
        missing = required - set(
            frame.columns
        )

        if missing:
            missing_columns = ", ".join(
                sorted(missing)
            )

            raise ValueError(
                f"{frame_name} is missing required columns: "
                f"{missing_columns}"
            )
