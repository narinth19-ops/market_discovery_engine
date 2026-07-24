from __future__ import annotations

import pandas as pd

from src.research.analysis.canonical_pattern_robustness_analyzer import (
    CanonicalPatternRobustnessAnalyzer,
)


def test_analyzer_returns_expected_columns() -> None:
    canonical_patterns = pd.DataFrame(
        {
            "canonical_rank": [1],
            "pattern": [
                "session=Asia",
            ],
        }
    )

    registry = pd.DataFrame(
        {
            "edge_id": ["EDGE_001"],
            "candidate": [
                "atr_regime=high__session=Asia",
            ],
            "historical_mean_r": [0.03],
            "forward_mean_r": [0.02],
        }
    )

    robustness = pd.DataFrame(
        {
            "edge_id": ["EDGE_001"],
            "candidate": [
                "atr_regime=high__session=Asia",
            ],
            "composite_robustness_score": [0.8],
        }
    )

    result = CanonicalPatternRobustnessAnalyzer().analyze(
        canonical_patterns=canonical_patterns,
        registry=registry,
        robustness=robustness,
        base_filters={
            "atr_regime": "high",
        },
    )

    assert list(result.columns) == [
        "canonical_rank",
        "pattern",
        "edge_count",
        "mean_robustness_score",
        "median_robustness_score",
        "min_robustness_score",
        "max_robustness_score",
        "robustness_std",
        "mean_historical_r",
        "mean_forward_r",
    ]
