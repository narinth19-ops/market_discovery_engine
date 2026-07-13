from __future__ import annotations

import pandas as pd

from scripts import run_candidate_discovery


class SpyInteractionSurvivalReport:
    def __init__(self) -> None:
        self.received: pd.DataFrame | None = None

    def build(
        self,
        observations: pd.DataFrame,
    ) -> pd.DataFrame:
        self.received = observations

        return pd.DataFrame(
            {
                "candidate": ["A"],
                "robustness_score": [1.5],
            }
        )


def test_build_interaction_survival_report_delegates() -> None:
    report = SpyInteractionSurvivalReport()

    observations = pd.DataFrame(
        {
            "candidate": ["A"],
            "test_year": [2024],
            "mean_r": [0.2],
            "profit_factor": [1.5],
        }
    )

    result = run_candidate_discovery.build_interaction_survival_report(
        observations,
        report=report,
    )

    assert report.received is observations

    pd.testing.assert_frame_equal(
        result,
        pd.DataFrame(
            {
                "candidate": ["A"],
                "robustness_score": [1.5],
            }
        ),
    )
