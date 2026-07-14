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
            "statistical_power": 0.85,
        }


def test_ranking_adapter_preserves_statistical_power(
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

    assert result.statistical_power == 0.85
