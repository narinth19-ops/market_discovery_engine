import pytest

from src.research.scoring.validated_edge_evidence_adapter import (
    ValidatedEdgeEvidenceAdapter,
)


class SpyPolicy:

    def __init__(self) -> None:
        self.called = False
        self.kwargs = None

    def build_score_input(self, **kwargs):
        self.called = True
        self.kwargs = kwargs
        return "score_input"


def test_evidence_adapter_delegates_to_policy() -> None:
    policy = SpyPolicy()

    adapter = ValidatedEdgeEvidenceAdapter(
        scoring_policy=policy,
    )

    statistical_result = type(
        "StatResult",
        (),
        {
            "p_value": 0.01,
            "effect_size": 0.8,
            "statistical_power": 0.9,
            "bootstrap_ci_lower": 0.2,
            "sample_size": 500,
        },
    )()

    robustness_result = type(
        "RobustnessResult",
        (),
        {
            "robustness_score": 85.0,
            "survival_rate": 0.8,
        },
    )()

    result = adapter.build_score_input(
        candidate_id="candidate_a",
        statistical_result=statistical_result,
        robustness_result=robustness_result,
        mean_r=0.25,
        profit_factor=1.8,
        years_tested=4,
    )

    assert result == "score_input"

    assert policy.called is True

    assert (
        policy.kwargs["candidate_id"]
        == "candidate_a"
    )


def test_missing_validation_field_fails() -> None:
    adapter = ValidatedEdgeEvidenceAdapter(
        scoring_policy=SpyPolicy(),
    )

    invalid_result = object()

    robustness_result = type(
        "RobustnessResult",
        (),
        {
            "robustness_score": 80.0,
            "survival_rate": 0.8,
        },
    )()

    with pytest.raises(AttributeError):
        adapter.build_score_input(
            candidate_id="candidate_invalid",
            statistical_result=invalid_result,
            robustness_result=robustness_result,
            mean_r=0.2,
            profit_factor=1.5,
            years_tested=3,
        )
