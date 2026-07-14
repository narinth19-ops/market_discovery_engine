from types import SimpleNamespace

from src.research.scoring.validated_edge_adapter import (
    ValidatedEdgeScoreInput,
)
from src.research.scoring.validated_edge_evidence_adapter import (
    ValidatedEdgeEvidenceAdapter,
)
from src.research.scoring.validated_edge_scoring_policy import (
    ValidatedEdgeScoringPolicy,
)


def test_evidence_adapter_builds_score_input_from_validation_results() -> None:
    statistical_result = SimpleNamespace(
        sample_size=500,
        effect_size=0.8,
        p_value=0.01,
        bootstrap_ci_lower=0.2,
        statistical_power=0.9,
    )

    robustness_result = SimpleNamespace(
        robustness_score=85.0,
        survival_rate=0.8,
    )

    adapter = ValidatedEdgeEvidenceAdapter(
        scoring_policy=ValidatedEdgeScoringPolicy(),
    )

    score_input = adapter.build_score_input(
        candidate_id="session=london__atr_regime=high",
        statistical_result=statistical_result,
        robustness_result=robustness_result,
        mean_r=0.25,
        profit_factor=1.8,
        years_tested=4,
    )

    assert isinstance(
        score_input,
        ValidatedEdgeScoreInput,
    )

    assert (
        score_input.candidate_id
        == "session=london__atr_regime=high"
    )

    assert 0 <= score_input.statistical_score <= 100
    assert 0 <= score_input.robustness_score <= 100
    assert 0 <= score_input.economic_score <= 100
    assert 0 <= score_input.reliability_score <= 100
