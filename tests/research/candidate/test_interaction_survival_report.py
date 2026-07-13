from __future__ import annotations

import pandas as pd

from src.research.candidate.interaction_survival_report import (
    InteractionSurvivalReport,
)


class SpyInteractionSurvivalAnalyzer:
    def __init__(self) -> None:
        self.received_observations: pd.DataFrame | None = None

    def summarize(
        self,
        observations: pd.DataFrame,
    ) -> pd.DataFrame:
        self.received_observations = observations

        return pd.DataFrame(
            {
                "candidate": ["B", "A"],
                "robustness_score": [4.5, 2.0],
            }
        )


def test_build_delegates_to_survival_analyzer() -> None:
    analyzer = SpyInteractionSurvivalAnalyzer()
    report = InteractionSurvivalReport(analyzer=analyzer)

    observations = pd.DataFrame(
        {
            "candidate": ["A", "B"],
            "test_year": [2019, 2020],
            "mean_r": [0.1, 0.2],
            "profit_factor": [1.0, 1.5],
        }
    )

    result = report.build(observations)

    assert analyzer.received_observations is observations

    pd.testing.assert_frame_equal(
        result,
        pd.DataFrame(
            {
                "candidate": ["B", "A"],
                "robustness_score": [4.5, 2.0],
            }
        ),
    )
