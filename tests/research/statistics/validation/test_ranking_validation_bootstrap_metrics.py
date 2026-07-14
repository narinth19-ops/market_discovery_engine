import pandas as pd

from src.research.statistics.validation import (
    candidate_validator,
)

from src.research.statistics.validation.ranking_validation import (
    RankingValidationAdapter,
)


class StubPipeline:
    def run(self, outcomes):
        return {
            "p_value": 0.01,
            "effect_size": 0.20,
            "bootstrap_ci_lower": 0.05,
            "bootstrap_ci_upper": 0.40,
        }


def test_ranking_adapter_preserves_bootstrap_metrics(
    monkeypatch,
):

    monkeypatch.setattr(
        candidate_validator,
        "build_default_statistical_method_pipeline",
        lambda: StubPipeline(),
    )

    adapter = RankingValidationAdapter()

    result = adapter.validate_candidate(
        candidate="session=London",
        outcomes=pd.Series(
            [0.1, 0.2, 0.3]
        ),
    )

    assert result.bootstrap_ci_lower == 0.05
    assert result.bootstrap_ci_upper == 0.40
