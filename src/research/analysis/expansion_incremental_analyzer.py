from __future__ import annotations

import pandas as pd


class ExpansionIncrementalAnalyzer:
    REQUIRED_EXPANSION_COLUMNS = {
        "candidate",
        "base_candidate",
        "added_dimension",
        "added_value",
    }

    REQUIRED_WALK_FORWARD_COLUMNS = {
        "candidate",
        "mean_r",
        "profit_factor",
        "count",
    }

    REQUIRED_STABILITY_COLUMNS = {
        "candidate",
        "stability_score",
    }

    REQUIRED_STABILITY_COLUMNS = {
        "candidate",
        "stability_score",
    }

    OUTPUT_COLUMNS = [
        "candidate",
        "base_candidate",
        "added_dimension",
        "added_value",
        "base_mean_r",
        "expansion_mean_r",
        "return_gain",
        "base_profit_factor",
        "expansion_profit_factor",
        "profit_factor_gain",
        "base_count",
        "expansion_count",
        "incremental_edge_score",
        "base_stability_score",
        "expansion_stability_score",
        "stability_gain",
    ]

    def analyze(
        self,
        *,
        expansion_candidates: pd.DataFrame,
        walk_forward: pd.DataFrame,
        stability: pd.DataFrame | None = None,
    ) -> pd.DataFrame:
        self._validate_columns(
            expansion_candidates,
            self.REQUIRED_EXPANSION_COLUMNS,
            "expansion candidates",
        )

        self._validate_columns(
            walk_forward,
            self.REQUIRED_WALK_FORWARD_COLUMNS,
            "walk forward",
        )

        expansions = expansion_candidates.copy()

        if stability is not None:
            self._validate_columns(
                stability,
                self.REQUIRED_STABILITY_COLUMNS,
                "stability",
            )


        if stability is not None:
            self._validate_columns(
                stability,
                self.REQUIRED_STABILITY_COLUMNS,
                "stability",
            )


        metrics = walk_forward.groupby(
            "candidate",
            as_index=False,
        ).agg(
            mean_r=("mean_r", "mean"),
            profit_factor=("profit_factor", "mean"),
            count=("count", "sum"),
        )

        child = expansions.merge(
            metrics,
            on="candidate",
            how="left",
            validate="many_to_one",
        )

        child = child.rename(
            columns={
                "mean_r": "expansion_mean_r",
                "profit_factor": "expansion_profit_factor",
                "count": "expansion_count",
            }
        )

        parent = metrics.rename(
            columns={
                "candidate": "base_candidate",
                "mean_r": "base_mean_r",
                "profit_factor": "base_profit_factor",
                "count": "base_count",
            }
        )

        result = child.merge(
            parent,
            on="base_candidate",
            how="left",
            validate="many_to_one",
        )

        result["return_gain"] = (
            result["expansion_mean_r"]
            - result["base_mean_r"]
        )

        result["profit_factor_gain"] = (
            result["expansion_profit_factor"]
            - result["base_profit_factor"]
        )

        result["incremental_edge_score"] = (
            result["return_gain"]
            + result["profit_factor_gain"]
        )

        result["base_stability_score"] = (
            result.get(
                "base_stability_score",
                pd.NA,
            )
        )

        if stability is not None:
            stability_metrics = stability[
                [
                    "candidate",
                    "stability_score",
                ]
            ].rename(
                columns={
                    "candidate": "candidate",
                    "stability_score": (
                        "expansion_stability_score"
                    ),
                }
            )

            result = result.merge(
                stability_metrics,
                on="candidate",
                how="left",
                validate="many_to_one",
            )

            result["stability_gain"] = (
                result[
                    "expansion_stability_score"
                ]
                - result[
                    "base_stability_score"
                ]
            )
        else:
            result["expansion_stability_score"] = pd.NA
            result["stability_gain"] = pd.NA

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
        missing = required - set(frame.columns)

        if missing:
            raise ValueError(
                f"{name} missing required columns: "
                f"{sorted(missing)}"
            )
