from __future__ import annotations

import pandas as pd

from scripts.run_canonical_edge_representative_registry import (
    run,
)


def test_run_canonical_edge_representative_registry(
    tmp_path,
) -> None:
    input_path = tmp_path / "input.csv"
    output_path = tmp_path / "output.csv"

    source = pd.DataFrame(
        {
            "family_id": [
                "FAMILY_0001",
                "FAMILY_0002",
            ],
            "candidate": [
                "atr_regime=high__parkinson_volatility_regime=high",
                "atr_regime=high__breakout_strength_bucket=Q3",
            ],
            "base_candidate": [
                "atr_regime=high",
                "atr_regime=high",
            ],
            "added_dimension": [
                "parkinson_volatility_regime",
                "breakout_strength_bucket",
            ],
            "added_value": [
                "high",
                "Q3",
            ],
            "return_gain": [
                0.01,
                0.02,
            ],
            "incremental_edge_score": [
                0.02,
                0.04,
            ],
            "expansion_stability_score": [
                1.0,
                0.9,
            ],
            "family_rank": [
                1,
                2,
            ],
            "family_score": [
                0.02,
                0.036,
            ],
            "robustness_rank": [
                1,
                2,
            ],
            "mean_yearly_r": [
                0.05,
                0.04,
            ],
            "positive_year_ratio": [
                1.0,
                0.9,
            ],
            "worst_year_r": [
                0.0,
                -0.01,
            ],
            "mean_profit_factor": [
                1.1,
                1.05,
            ],
            "mean_trades_per_year": [
                1000,
                2000,
            ],
            "total_candidates": [
                42,
                42,
            ],
            "canonical_candidates": [
                42,
                42,
            ],
            "dominated_candidates": [
                0,
                0,
            ],
            "canonical_ratio": [
                1.0,
                1.0,
            ],
        }
    )

    source.to_csv(
        input_path,
        index=False,
    )

    result = run(
        input_path=input_path,
        output_path=output_path,
    )

    assert len(result) == 2
    assert output_path.exists()

    assert (
        result["representative_rank"]
        .tolist()
        ==
        [1, 1]
    )

    assert (
        "representative_score"
        in result.columns
    )
