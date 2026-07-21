from __future__ import annotations

import pandas as pd


class ValidatedEdgePatternRanker:
    PATTERN_REQUIRED_COLUMNS = {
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
    }

    SELECTION_REQUIRED_COLUMNS = {
        "selected",
        "historical_mean_r",
        "historical_mean_profit_factor",
        "stability_score",
        "effect_size",
    }

    OUTPUT_COLUMNS = [
        "pattern_rank",
        "pattern_size",
        "pattern",
        "validated_edges",
        "all_candidates",
        "validated_support",
        "candidate_support",
        "confidence",
        "lift",
        "base_validation_rate",
        "posterior_confidence",
        "posterior_lift",
        "support_reliability",
        "mean_historical_r",
        "mean_historical_profit_factor",
        "mean_stability_score",
        "mean_effect_size",
        "historical_r_gain",
        "profit_factor_gain",
        "stability_gain",
        "effect_size_gain",
        "confidence_score",
        "lift_score",
        "historical_r_gain_score",
        "profit_factor_gain_score",
        "stability_gain_score",
        "effect_size_gain_score",
        "pattern_score",
    ]

    def __init__(
        self,
        *,
        confidence_weight: float = 0.30,
        lift_weight: float = 0.25,
        historical_r_gain_weight: float = 0.20,
        profit_factor_gain_weight: float = 0.10,
        stability_gain_weight: float = 0.10,
        effect_size_gain_weight: float = 0.05,
        prior_strength: float = 10.0,
    ) -> None:
        if prior_strength <= 0.0:
            raise ValueError(
                "prior_strength must be positive"
            )

        weights = {
            "confidence": confidence_weight,
            "lift": lift_weight,
            "historical_r_gain": (
                historical_r_gain_weight
            ),
            "profit_factor_gain": (
                profit_factor_gain_weight
            ),
            "stability_gain": (
                stability_gain_weight
            ),
            "effect_size_gain": (
                effect_size_gain_weight
            ),
        }

        if any(
            weight < 0.0
            for weight in weights.values()
        ):
            raise ValueError(
                "weights must be non-negative"
            )

        if abs(
            sum(weights.values()) - 1.0
        ) > 1e-9:
            raise ValueError(
                "weights must sum to 1.0"
            )

        self._weights = weights
        self._prior_strength = float(
            prior_strength
        )

    def rank(
        self,
        *,
        pattern_summary: pd.DataFrame,
        selection_report: pd.DataFrame,
    ) -> pd.DataFrame:
        if pattern_summary.empty:
            raise ValueError(
                "pattern summary must not be empty"
            )

        self._validate_columns(
            frame=pattern_summary,
            required=self.PATTERN_REQUIRED_COLUMNS,
            frame_name="pattern summary",
        )

        self._validate_columns(
            frame=selection_report,
            required=self.SELECTION_REQUIRED_COLUMNS,
            frame_name="selection report",
        )

        selected_mask = (
            selection_report["selected"]
            .fillna(False)
            .astype(bool)
        )

        selected = selection_report.loc[
            selected_mask
        ]

        if selected.empty:
            raise ValueError(
                "selection report must contain selected edges"
            )

        baseline_historical_r = selected[
            "historical_mean_r"
        ].mean()

        baseline_profit_factor = selected[
            "historical_mean_profit_factor"
        ].mean()

        baseline_stability = selected[
            "stability_score"
        ].mean()

        baseline_effect_size = selected[
            "effect_size"
        ].mean()

        result = pattern_summary.copy()

        base_validation_rate = (
            selected_mask.sum()
            / len(selection_report)
        )

        result["base_validation_rate"] = (
            base_validation_rate
        )

        result["support_reliability"] = (
            result["all_candidates"]
            / (
                result["all_candidates"]
                + self._prior_strength
            )
        )

        prior_validated_edges = (
            self._prior_strength
            * base_validation_rate
        )

        result["posterior_confidence"] = (
            result["validated_edges"]
            + prior_validated_edges
        ) / (
            result["all_candidates"]
            + self._prior_strength
        )

        if base_validation_rate > 0.0:
            result["posterior_lift"] = (
                result["posterior_confidence"]
                / base_validation_rate
            )
        else:
            result["posterior_lift"] = 0.0

        result["historical_r_gain"] = (
            result["mean_historical_r"]
            - baseline_historical_r
        )

        result["profit_factor_gain"] = (
            result[
                "mean_historical_profit_factor"
            ]
            - baseline_profit_factor
        )

        result["stability_gain"] = (
            result["mean_stability_score"]
            - baseline_stability
        )

        result["effect_size_gain"] = (
            result["mean_effect_size"]
            - baseline_effect_size
        )

        score_sources = {
            "confidence_score": (
                "posterior_confidence"
            ),
            "lift_score": "posterior_lift",
            "historical_r_gain_score": (
                "historical_r_gain"
            ),
            "profit_factor_gain_score": (
                "profit_factor_gain"
            ),
            "stability_gain_score": (
                "stability_gain"
            ),
            "effect_size_gain_score": (
                "effect_size_gain"
            ),
        }

        for score_column, source_column in (
            score_sources.items()
        ):
            result[score_column] = (
                self._min_max_normalize(
                    result[source_column]
                )
            )

        result["pattern_score"] = (
            self._weights["confidence"]
            * result["confidence_score"]
            + self._weights["lift"]
            * result["lift_score"]
            + self._weights[
                "historical_r_gain"
            ]
            * result[
                "historical_r_gain_score"
            ]
            + self._weights[
                "profit_factor_gain"
            ]
            * result[
                "profit_factor_gain_score"
            ]
            + self._weights[
                "stability_gain"
            ]
            * result[
                "stability_gain_score"
            ]
            + self._weights[
                "effect_size_gain"
            ]
            * result[
                "effect_size_gain_score"
            ]
        )

        result = (
            result.sort_values(
                by=[
                    "pattern_score",
                    "validated_edges",
                    "posterior_confidence",
                    "posterior_lift",
                    "pattern",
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

        result.insert(
            0,
            "pattern_rank",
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
    def _min_max_normalize(
        values: pd.Series,
    ) -> pd.Series:
        numeric = pd.to_numeric(
            values,
            errors="coerce",
        )

        minimum = numeric.min()
        maximum = numeric.max()

        if pd.isna(minimum) or pd.isna(maximum):
            raise ValueError(
                "score inputs must contain numeric values"
            )

        if maximum == minimum:
            return pd.Series(
                1.0,
                index=numeric.index,
                dtype=float,
            )

        return (
            numeric - minimum
        ) / (
            maximum - minimum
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
