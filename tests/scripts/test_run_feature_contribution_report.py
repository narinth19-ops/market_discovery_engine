from __future__ import annotations

from pathlib import Path

import pandas as pd

from scripts.run_feature_contribution_report import run


def test_run_feature_contribution_report_creates_output(
    tmp_path: Path,
) -> None:
    stability_path = tmp_path / "candidate_stability.csv"
    survival_path = tmp_path / "interaction_survival_report.csv"
    validated_path = tmp_path / "validated_edge_report.csv"
    output_path = tmp_path / "feature_contribution_report.csv"

    candidates = [
        "atr_regime=high__breakout_strength_bucket=Q3",
        "atr_regime=high__breakout_strength_bucket=Q4",
    ]

    pd.DataFrame(
        {
            "candidate": candidates,
            "stability_score": [
                0.70,
                0.90,
            ],
        }
    ).to_csv(
        stability_path,
        index=False,
    )

    pd.DataFrame(
        {
            "candidate": candidates,
            "years": [
                11,
                11,
            ],
            "mean_r": [
                0.02,
                0.04,
            ],
            "avg_profit_factor": [
                1.04,
                1.09,
            ],
            "robustness_score": [
                11.44,
                11.99,
            ],
        }
    ).to_csv(
        survival_path,
        index=False,
    )

    pd.DataFrame(
        {
            "candidate": candidates,
            "effect_size": [
                0.01,
                0.05,
            ],
            "is_significant": [
                False,
                True,
            ],
        }
    ).to_csv(
        validated_path,
        index=False,
    )

    result = run(
        stability_path=stability_path,
        survival_path=survival_path,
        validated_path=validated_path,
        output_path=output_path,
        minimum_candidate_count=1,
    )

    assert output_path.exists()
    assert not result.empty

    assert result.columns.tolist() == [
        "feature_family",
        "feature_value",
        "candidate_count",
        "validated_count",
        "validated_ratio",
        "validated_ratio_percentile",
        "mean_effect_size",
        "effect_size_percentile",
        "mean_profit_factor",
        "mean_r",
        "mean_stability_score",
        "stability_percentile",
        "mean_robustness_score",
        "dominance_score",
        "classification",
    ]
