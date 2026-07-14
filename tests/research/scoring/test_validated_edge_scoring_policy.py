from src.research.scoring.validated_edge_adapter import (
    ValidatedEdgeScoreInput,
)

from src.research.scoring.validated_edge_scoring_policy import (
    ValidatedEdgeScoringPolicy,
)


def test_policy_builds_score_input_from_research_metrics() -> None:
    policy = ValidatedEdgeScoringPolicy()

    score_input = policy.build_score_input(
        candidate_id="session=london__atr_regime=high",
        p_value=0.01,
        effect_size=0.8,
        statistical_power=0.9,
        bootstrap_ci_lower=0.2,
        robustness_score=85.0,
        survival_rate=0.8,
        mean_r=0.25,
        profit_factor=1.8,
        sample_size=500,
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
