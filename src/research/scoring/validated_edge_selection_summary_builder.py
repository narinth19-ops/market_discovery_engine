from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class ValidatedEdgeSelectionSummaryBuilder:
    REQUIRED_COLUMNS = (
        "selected",
        "failed_rules",
    )

    SELECTION_SUMMARY_COLUMNS = (
        "metric",
        "value",
    )

    FAILURE_SUMMARY_COLUMNS = (
        "failed_rule",
        "rejected_candidates",
        "rejected_ratio",
    )

    def build_selection_summary(
        self,
        selection_report: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(
            selection_report
        )

        total_candidates = len(
            selection_report
        )

        selected_candidates = int(
            selection_report[
                "selected"
            ].fillna(
                False
            ).astype(
                bool
            ).sum()
        )

        rejected_candidates = (
            total_candidates
            - selected_candidates
        )

        selection_rate = (
            selected_candidates
            / total_candidates
            if total_candidates
            else 0.0
        )

        return pd.DataFrame(
            [
                {
                    "metric": "total_candidates",
                    "value": float(
                        total_candidates
                    ),
                },
                {
                    "metric": "selected_candidates",
                    "value": float(
                        selected_candidates
                    ),
                },
                {
                    "metric": "rejected_candidates",
                    "value": float(
                        rejected_candidates
                    ),
                },
                {
                    "metric": "selection_rate",
                    "value": float(
                        selection_rate
                    ),
                },
            ],
            columns=list(
                self.SELECTION_SUMMARY_COLUMNS
            ),
        )

    def build_failure_summary(
        self,
        selection_report: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(
            selection_report
        )

        rejected = selection_report.loc[
            ~selection_report[
                "selected"
            ].fillna(
                False
            ).astype(
                bool
            )
        ]

        rejected_candidates = len(
            rejected
        )

        if rejected_candidates == 0:
            return pd.DataFrame(
                columns=list(
                    self.FAILURE_SUMMARY_COLUMNS
                )
            ).astype(
                {
                    "failed_rule": "object",
                    "rejected_candidates": (
                        "int64"
                    ),
                    "rejected_ratio": "float64",
                }
            )

        rules = (
            rejected[
                "failed_rules"
            ]
            .fillna(
                ""
            )
            .astype(
                str
            )
            .str.split(
                ";"
            )
            .explode()
            .str.strip()
        )

        rules = rules.loc[
            rules.ne(
                ""
            )
        ]

        counts = (
            rules.value_counts()
            .rename_axis(
                "failed_rule"
            )
            .reset_index(
                name="rejected_candidates"
            )
        )

        counts["rejected_ratio"] = (
            counts[
                "rejected_candidates"
            ]
            / rejected_candidates
        )

        return (
            counts.sort_values(
                [
                    "rejected_candidates",
                    "failed_rule",
                ],
                ascending=[
                    False,
                    True,
                ],
                kind="stable",
            )
            .reset_index(
                drop=True
            )
            .loc[
                :,
                list(
                    self.FAILURE_SUMMARY_COLUMNS
                ),
            ]
        )

    def _validate_columns(
        self,
        selection_report: pd.DataFrame,
    ) -> None:
        missing = sorted(
            set(
                self.REQUIRED_COLUMNS
            )
            - set(
                selection_report.columns
            )
        )

        if missing:
            raise ValueError(
                "Missing required selection report "
                "columns: "
                + ", ".join(
                    missing
                )
            )
