import pandas as pd

from src.research.statistics.validation import (
    candidate_validator,
)


class StubPipeline:
    def run(self, outcomes):
        return {
            "p_value": 0.01,
            "effect_size": 0.20,
            "bootstrap_ci_lower": 0.05,
            "bootstrap_ci_upper": 0.40,
        }


def test_validator_propagates_bootstrap_metrics(
    monkeypatch,
):

    monkeypatch.setattr(
        candidate_validator,
        "build_default_statistical_method_pipeline",
        lambda: StubPipeline(),
    )

    validator = (
        candidate_validator.CandidateStatisticalValidator()
    )

    result = validator.validate(
        candidate="session=London",
        outcomes=pd.Series(
            [0.1, 0.2, 0.3]
        ),
        min_samples=3,
    )

    assert result.bootstrap_ci_lower == 0.05
    assert result.bootstrap_ci_upper == 0.40
