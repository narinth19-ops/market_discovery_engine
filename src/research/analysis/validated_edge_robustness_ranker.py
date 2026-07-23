from __future__ import annotations

import math

import pandas as pd


class ValidatedEdgeRobustnessRanker:
    REQUIRED_COLUMNS = (
        "edge_id",
        "candidate",
        "historical_positive_ratio",
        "historical_mean_r",
        "historical_mean_profit_factor",
        "forward_mean_r",
        "forward_profit_factor",
        "effect_size",
        "adjusted_p_value",
        "stability_score",
        "worst_fold_outcome",
        "survival_robustness_score",
    )

    OUTPUT_COLUMNS = (
        "robustness_rank",
        "edge_id",
        "candidate",
        "historical_consistency_score",
        "historical_return_score",
        "historical_profit_factor_score",
        "forward_return_score",
        "forward_profit_factor_score",
        "effect_size_score",
        "statistical_significance_score",
        "stability_score_normalized",
        "worst_fold_score",
        "survival_score",
        "composite_robustness_score",
    )

    def __init__(
        self,
        *,
        historical_consistency_weight: float = 0.10,
        historical_return_weight: float = 0.10,
        historical_profit_factor_weight: float = 0.10,
        forward_return_weight: float = 0.15,
        forward_profit_factor_weight: float = 0.10,
        effect_size_weight: float = 0.10,
        statistical_significance_weight: float = 0.10,
        stability_weight: float = 0.10,
        worst_fold_weight: float = 0.10,
        survival_weight: float = 0.05,
    ) -> None:
        weights = {
            "historical_consistency": (
                historical_consistency_weight
            ),
            "historical_return": (
                historical_return_weight
            ),
            "historical_profit_factor": (
                historical_profit_factor_weight
            ),
            "forward_return": (
                forward_return_weight
            ),
            "forward_profit_factor": (
                forward_profit_factor_weight
            ),
            "effect_size": effect_size_weight,
            "statistical_significance": (
                statistical_significance_weight
            ),
            "stability": stability_weight,
            "worst_fold": worst_fold_weight,
            "survival": survival_weight,
        }

        if any(
            weight < 0.0
            for weight in weights.values()
        ):
            raise ValueError(
                "weights must be non-negative"
            )

        if not math.isclose(
            sum(weights.values()),
            1.0,
            rel_tol=0.0,
            abs_tol=1e-9,
        ):
            raise ValueError(
                "weights must sum to 1.0"
            )

        self._weights = weights

    def rank(
        self,
        registry: pd.DataFrame,
    ) -> pd.DataFrame:
        if registry.empty:
            raise ValueError(
                "registry must not be empty"
            )

        missing_columns = [
            column
            for column in self.REQUIRED_COLUMNS
            if column not in registry.columns
        ]

        if missing_columns:
            raise ValueError(
                "registry missing required columns: "
                + ", ".join(missing_columns)
            )

        frame = registry.loc[
            :,
            list(self.REQUIRED_COLUMNS),
        ].copy()

        if frame["edge_id"].duplicated().any():
            raise ValueError(
                "registry contains duplicate edge_id"
            )

        if frame["candidate"].duplicated().any():
            raise ValueError(
                "registry contains duplicate candidate"
            )

        metric_columns = [
            column
            for column in self.REQUIRED_COLUMNS
            if column
            not in {
                "edge_id",
                "candidate",
            }
        ]

        for column in metric_columns:
            values = pd.to_numeric(
                frame[column],
                errors="coerce",
            )

            if values.isna().any():
                raise ValueError(
                    f"{column} must contain finite values"
                )

            if not values.map(math.isfinite).all():
                raise ValueError(
                    f"{column} must contain finite values"
                )

            frame[column] = values.astype(float)

        frame[
            "historical_consistency_score"
        ] = self._min_max_normalize(
            frame["historical_positive_ratio"]
        )

        frame[
            "historical_return_score"
        ] = self._min_max_normalize(
            frame["historical_mean_r"]
        )

        frame[
            "historical_profit_factor_score"
        ] = self._min_max_normalize(
            frame[
                "historical_mean_profit_factor"
            ]
        )

        frame[
            "forward_return_score"
        ] = self._min_max_normalize(
            frame["forward_mean_r"]
        )

        frame[
            "forward_profit_factor_score"
        ] = self._min_max_normalize(
            frame["forward_profit_factor"]
        )

        frame[
            "effect_size_score"
        ] = self._min_max_normalize(
            frame["effect_size"]
        )

        significance_evidence = (
            -frame["adjusted_p_value"].clip(
                lower=1e-300
            ).map(math.log10)
        )

        frame[
            "statistical_significance_score"
        ] = self._min_max_normalize(
            significance_evidence
        )

        frame[
            "stability_score_normalized"
        ] = self._min_max_normalize(
            frame["stability_score"]
        )

        frame[
            "worst_fold_score"
        ] = self._min_max_normalize(
            frame["worst_fold_outcome"]
        )

        frame[
            "survival_score"
        ] = self._min_max_normalize(
            frame["survival_robustness_score"]
        )

        frame[
            "composite_robustness_score"
        ] = (
            self._weights[
                "historical_consistency"
            ]
            * frame[
                "historical_consistency_score"
            ]
            + self._weights[
                "historical_return"
            ]
            * frame[
                "historical_return_score"
            ]
            + self._weights[
                "historical_profit_factor"
            ]
            * frame[
                "historical_profit_factor_score"
            ]
            + self._weights[
                "forward_return"
            ]
            * frame[
                "forward_return_score"
            ]
            + self._weights[
                "forward_profit_factor"
            ]
            * frame[
                "forward_profit_factor_score"
            ]
            + self._weights["effect_size"]
            * frame["effect_size_score"]
            + self._weights[
                "statistical_significance"
            ]
            * frame[
                "statistical_significance_score"
            ]
            + self._weights["stability"]
            * frame[
                "stability_score_normalized"
            ]
            + self._weights["worst_fold"]
            * frame["worst_fold_score"]
            + self._weights["survival"]
            * frame["survival_score"]
        )

        frame = (
            frame.sort_values(
                by=[
                    "composite_robustness_score",
                    "worst_fold_score",
                    "forward_return_score",
                    "effect_size_score",
                    "edge_id",
                ],
                ascending=[
                    False,
                    False,
                    False,
                    False,
                    True,
                ],
                kind="stable",
            )
            .reset_index(drop=True)
        )

        frame.insert(
            0,
            "robustness_rank",
            range(
                1,
                len(frame) + 1,
            ),
        )

        return frame.loc[
            :,
            list(self.OUTPUT_COLUMNS),
        ]

    @staticmethod
    def _min_max_normalize(
        values: pd.Series,
    ) -> pd.Series:
        numeric = pd.to_numeric(
            values,
            errors="raise",
        ).astype(float)

        minimum = float(numeric.min())
        maximum = float(numeric.max())

        if math.isclose(
            minimum,
            maximum,
            rel_tol=0.0,
            abs_tol=1e-15,
        ):
            return pd.Series(
                1.0,
                index=numeric.index,
                dtype=float,
            )

        return (
            (numeric - minimum)
            / (maximum - minimum)
        ).clip(
            lower=0.0,
            upper=1.0,
        )
