from __future__ import annotations

import pandas as pd

from src.research.analysis.canonical_edge_representative_registry import (
    CanonicalEdgeRepresentativeRegistry,
)


def test_build_canonical_edge_representative_registry() -> None:
    source = pd.DataFrame(
        {
            "family_id": [
                "FAMILY_0001",
                "FAMILY_0001",
                "FAMILY_0002",
            ],
            "candidate": [
                "candidate_a",
                "candidate_b",
                "candidate_c",
            ],
            "base_candidate": [
                "base_a",
                "base_b",
                "base_c",
            ],
            "added_dimension": [
                "breakout_strength_bucket",
                "breakout_strength_bucket",
                "parkinson_volatility_regime",
            ],
            "added_value": [
                "Q3",
                "Q3",
                "high",
            ],
            "incremental_edge_score": [
                0.05,
                0.03,
                0.02,
            ],
            "expansion_stability_score": [
                1.0,
                0.9,
                1.0,
            ],
            "mean_yearly_r": [
                0.04,
                0.03,
                0.02,
            ],
            "positive_year_ratio": [
                1.0,
                0.9,
                1.0,
            ],
            "worst_year_r": [
                0.01,
                0.0,
                0.005,
            ],
            "mean_profit_factor": [
                1.1,
                1.05,
                1.02,
            ],
            "mean_trades_per_year": [
                2000,
                1500,
                1000,
            ],
        }
    )

    result = (
        CanonicalEdgeRepresentativeRegistry()
        .build(source)
    )

    row = result.iloc[0]

    assert row["candidate"] == "candidate_a"
    assert row["added_dimension"] == (
        "breakout_strength_bucket"
    )
    assert row["added_value"] == "Q3"
    assert row["representative_rank"] == 1
