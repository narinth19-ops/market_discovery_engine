from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.research.candidate.canonical import (
    canonical_candidate_name,
)
from src.research.candidate.parser import (
    CandidateParser,
)


@dataclass(frozen=True)
class ValidatedEdgeRegistryBuilder:

    RANKING_COLUMNS = (
        "candidate",
        "years_tested",
        "total_trades",
        "mean_profit_factor",
        "median_profit_factor",
        "mean_r",
        "profitable_years",
        "consistency",
    )

    VALIDATION_COLUMNS = (
        "candidate",
        "effect_size",
        "adjusted_p_value",
    )

    FORWARD_COLUMNS = (
        "candidate",
        "count",
        "mean_r",
        "median_r",
        "profit_factor",
        "win_rate",
        "test_year",
    )

    STABILITY_COLUMNS = (
        "candidate",
        "positive_fold_ratio",
        "worst_fold_outcome",
        "stability_score",
    )

    SURVIVAL_COLUMNS = (
        "candidate",
        "years",
        "mean_r",
        "mean_r_std",
        "avg_profit_factor",
        "min_profit_factor",
        "robustness_score",
    )

    OUTPUT_COLUMNS = (
        "edge_id",
        "candidate",
        "historical_years",
        "historical_positive_years",
        "historical_positive_ratio",
        "historical_mean_r",
        "historical_median_profit_factor",
        "historical_mean_profit_factor",
        "historical_sample_size",
        "forward_year",
        "forward_sample_size",
        "forward_mean_r",
        "forward_median_r",
        "forward_profit_factor",
        "forward_win_rate",
        "effect_size",
        "adjusted_p_value",
        "positive_fold_ratio",
        "worst_fold_outcome",
        "stability_score",
        "survival_years",
        "survival_mean_r",
        "survival_mean_r_std",
        "survival_avg_profit_factor",
        "survival_min_profit_factor",
        "survival_robustness_score",
    )

    def build(
        self,
        *,
        ranking: pd.DataFrame,
        validation: pd.DataFrame,
        forward: pd.DataFrame,
        stability: pd.DataFrame,
        survival: pd.DataFrame,
    ) -> pd.DataFrame:
        frames = {
            "ranking": self._prepare(
                name="ranking",
                frame=ranking,
                required_columns=self.RANKING_COLUMNS,
            ),
            "validation": self._prepare(
                name="validation",
                frame=validation,
                required_columns=self.VALIDATION_COLUMNS,
            ),
            "forward": self._prepare(
                name="forward",
                frame=forward,
                required_columns=self.FORWARD_COLUMNS,
            ),
            "stability": self._prepare(
                name="stability",
                frame=stability,
                required_columns=self.STABILITY_COLUMNS,
            ),
            "survival": self._prepare(
                name="survival",
                frame=survival,
                required_columns=self.SURVIVAL_COLUMNS,
            ),
        }

        self._require_matching_candidate_sets(
            frames
        )

        ranking_frame = frames["ranking"].rename(
            columns={
                "years_tested": "historical_years",
                "profitable_years": (
                    "historical_positive_years"
                ),
                "consistency": (
                    "historical_positive_ratio"
                ),
                "mean_r": "historical_mean_r",
                "median_profit_factor": (
                    "historical_median_profit_factor"
                ),
                "mean_profit_factor": (
                    "historical_mean_profit_factor"
                ),
                "total_trades": (
                    "historical_sample_size"
                ),
            }
        )

        validation_frame = frames[
            "validation"
        ].drop(
            columns=["candidate"]
        )

        forward_frame = frames["forward"].rename(
            columns={
                "test_year": "forward_year",
                "count": "forward_sample_size",
                "mean_r": "forward_mean_r",
                "median_r": "forward_median_r",
                "profit_factor": (
                    "forward_profit_factor"
                ),
                "win_rate": "forward_win_rate",
            }
        ).drop(
            columns=["candidate"]
        )

        stability_frame = frames[
            "stability"
        ].drop(
            columns=["candidate"]
        )

        survival_frame = frames["survival"].rename(
            columns={
                "years": "survival_years",
                "mean_r": "survival_mean_r",
                "mean_r_std": (
                    "survival_mean_r_std"
                ),
                "avg_profit_factor": (
                    "survival_avg_profit_factor"
                ),
                "min_profit_factor": (
                    "survival_min_profit_factor"
                ),
                "robustness_score": (
                    "survival_robustness_score"
                ),
            }
        ).drop(
            columns=["candidate"]
        )

        result = (
            ranking_frame
            .merge(
                validation_frame,
                on="_canonical_candidate",
                validate="one_to_one",
            )
            .merge(
                forward_frame,
                on="_canonical_candidate",
                validate="one_to_one",
            )
            .merge(
                stability_frame,
                on="_canonical_candidate",
                validate="one_to_one",
            )
            .merge(
                survival_frame,
                on="_canonical_candidate",
                validate="one_to_one",
            )
        )

        result["candidate"] = result[
            "_canonical_candidate"
        ]

        result = result.sort_values(
            "candidate",
            kind="stable",
        ).reset_index(
            drop=True
        )

        width = max(
            3,
            len(str(len(result))),
        )

        result.insert(
            0,
            "edge_id",
            [
                f"EDGE_{index:0{width}d}"
                for index in range(
                    1,
                    len(result) + 1,
                )
            ],
        )

        return result.loc[
            :,
            list(self.OUTPUT_COLUMNS),
        ]

    def _prepare(
        self,
        *,
        name: str,
        frame: pd.DataFrame,
        required_columns: tuple[str, ...],
    ) -> pd.DataFrame:
        missing_columns = [
            column
            for column in required_columns
            if column not in frame.columns
        ]

        if missing_columns:
            raise ValueError(
                f"{name} missing required columns: "
                + ", ".join(missing_columns)
            )

        prepared = frame.loc[
            :,
            list(required_columns),
        ].copy()

        parser = CandidateParser()

        prepared["_canonical_candidate"] = (
            prepared["candidate"].map(
                lambda candidate: (
                    canonical_candidate_name(
                        parser.parse(
                            str(candidate)
                        )
                    )
                )
            )
        )

        duplicates = prepared[
            "_canonical_candidate"
        ].duplicated(
            keep=False
        )

        if duplicates.any():
            raise ValueError(
                "Duplicate canonical candidate "
                f"in {name}"
            )

        return prepared

    @staticmethod
    def _require_matching_candidate_sets(
        frames: dict[str, pd.DataFrame],
    ) -> None:
        candidate_sets = {
            name: set(
                frame["_canonical_candidate"]
            )
            for name, frame in frames.items()
        }

        reference_name = next(
            iter(candidate_sets)
        )

        reference_candidates = candidate_sets[
            reference_name
        ]

        mismatched = [
            name
            for name, candidates
            in candidate_sets.items()
            if candidates != reference_candidates
        ]

        if mismatched:
            raise ValueError(
                "Candidate set mismatch: "
                + ", ".join(mismatched)
            )
