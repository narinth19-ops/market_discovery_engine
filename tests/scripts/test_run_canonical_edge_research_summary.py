from pathlib import Path

import pandas as pd

import scripts.run_canonical_edge_research_summary as runner


def test_run_builds_canonical_edge_summary(
    tmp_path: Path,
) -> None:
    hierarchy_path = tmp_path / "hierarchy.csv"
    family_ranking_path = tmp_path / "family_ranking.csv"
    robustness_path = tmp_path / "robustness.csv"
    dominance_path = tmp_path / "dominance.csv"
    output_path = tmp_path / "summary.csv"

    pd.DataFrame(
        {
            "family_id": ["FAMILY_0001"],
            "parent_pattern": ["atr_regime=high"],
            "child_pattern": [
                "atr_regime=high__breakout_strength_bucket=Q3"
            ],
            "added_dimension": [
                "breakout_strength_bucket"
            ],
            "added_value": ["Q3"],
            "hierarchy_depth": [1],
            "return_gain": [0.01],
            "incremental_edge_score": [0.02],
            "expansion_stability_score": [1.0],
        }
    ).to_csv(
        hierarchy_path,
        index=False,
    )

    pd.DataFrame(
        {
            "family_rank": [1],
            "added_dimension": [
                "breakout_strength_bucket"
            ],
            "added_value": ["Q3"],
            "refinement_count": [1],
            "mean_return_gain": [0.01],
            "mean_incremental_edge_score": [0.02],
            "mean_stability_score": [1.0],
            "family_score": [0.02],
        }
    ).to_csv(
        family_ranking_path,
        index=False,
    )

    pd.DataFrame(
        {
            "family_rank": [1],
            "family_id": ["FAMILY_0001"],
            "added_dimension": [
                "breakout_strength_bucket"
            ],
            "added_value": ["Q3"],
            "family_score": [0.5],
            "mean_yearly_r": [0.03],
            "positive_year_ratio": [1.0],
            "worst_year_r": [0.01],
            "mean_profit_factor": [1.1],
            "mean_trades_per_year": [1000],
        }
    ).to_csv(
        robustness_path,
        index=False,
    )

    pd.DataFrame(
        {
            "total_candidates": [119],
            "canonical_candidates": [42],
            "dominated_candidates": [77],
            "canonical_ratio": [0.352941],
        }
    ).to_csv(
        dominance_path,
        index=False,
    )

    result = runner.run(
        hierarchy_path=hierarchy_path,
        family_ranking_path=family_ranking_path,
        robustness_path=robustness_path,
        dominance_path=dominance_path,
        output_path=output_path,
    )

    assert len(result) == 1

    assert (
        result.iloc[0]["candidate"]
        == "atr_regime=high__breakout_strength_bucket=Q3"
    )

    assert (
        result.iloc[0]["robustness_rank"]
        == 1
    )

    assert (
        result.iloc[0]["canonical_candidates"]
        == 42
    )

    assert output_path.exists()
