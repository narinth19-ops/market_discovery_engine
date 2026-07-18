from __future__ import annotations

from typing import Sequence

from src.research.candidate.evaluator import CandidateResult


class CandidateRanker:
    def rank(
        self,
        results: Sequence[CandidateResult],
        min_trades: int = 0,
    ) -> list[CandidateResult]:
        eligible = [
            result
            for result in results
            if result.trades >= min_trades
        ]

        return sorted(
            eligible,
            key=lambda result: (
                result.profit_factor,
                result.expectancy,
                result.win_rate,
                result.trades,
            ),
            reverse=True,
        )

    def rank_frame(
        self,
        results,
        *,
        excluded_years: set[int] | None = None,
    ):
        required = {"candidate", "profit_factor", "mean_r", "count", "test_year"}

        missing = required - set(results.columns)

        if missing:
            raise ValueError(
                f"Missing required ranking columns: {sorted(missing)}"
            )

        if excluded_years:
            results = results[
                ~results["test_year"].isin(excluded_years)
            ]

        yearly_results = (
            results.groupby(
                ["candidate", "test_year"],
                dropna=False,
            )
            .agg(
                total_trades=("count", "sum"),
                profit_factor=("profit_factor", "mean"),
                mean_r=("mean_r", "mean"),
            )
            .reset_index()
        )

        summary = (
            yearly_results.groupby(
                "candidate",
                dropna=False,
            )
            .agg(
                years_tested=("test_year", "nunique"),
                total_trades=("total_trades", "sum"),
                mean_profit_factor=("profit_factor", "mean"),
                median_profit_factor=("profit_factor", "median"),
                mean_r=("mean_r", "mean"),
                profitable_years=(
                    "profit_factor",
                    lambda s: (s > 1.0).sum(),
                ),
            )
            .reset_index()
        )

        summary["consistency"] = (
            summary["profitable_years"] / summary["years_tested"]
        )

        summary["robustness_score"] = (
            summary["mean_profit_factor"].fillna(0)
            * summary["consistency"].fillna(0)
            * summary["total_trades"].clip(lower=1).pow(0.5)
        )

        return summary.sort_values(
            by=[
                "robustness_score",
                "mean_profit_factor",
                "total_trades",
            ],
            ascending=False,
        ).reset_index(drop=True)
