from src.research.scoring.validated_edge_scoring_policy import (
    ValidatedEdgeScoringPolicy,
)


def test_policy_clamps_scores_between_zero_and_hundred() -> None:
    policy = ValidatedEdgeScoringPolicy()

    result = policy.build_score_input(
        candidate_id="extreme_candidate",
        p_value=-1.0,
        effect_size=100.0,
        statistical_power=10.0,
        bootstrap_ci_lower=100.0,
        robustness_score=500.0,
        survival_rate=10.0,
        mean_r=100.0,
        profit_factor=100.0,
        sample_size=100000,
        years_tested=100,
    )

    assert 0 <= result.statistical_score <= 100
    assert 0 <= result.robustness_score <= 100
    assert 0 <= result.economic_score <= 100
    assert 0 <= result.reliability_score <= 100


def test_stronger_metrics_produce_higher_scores() -> None:
    policy = ValidatedEdgeScoringPolicy()

    weak = policy.build_score_input(
        candidate_id="weak",
        p_value=0.2,
        effect_size=0.1,
        statistical_power=0.2,
        bootstrap_ci_lower=-0.5,
        robustness_score=20.0,
        survival_rate=0.2,
        mean_r=-0.2,
        profit_factor=0.5,
        sample_size=20,
        years_tested=1,
    )

    strong = policy.build_score_input(
        candidate_id="strong",
        p_value=0.01,
        effect_size=0.8,
        statistical_power=0.9,
        bootstrap_ci_lower=0.2,
        robustness_score=90.0,
        survival_rate=0.9,
        mean_r=0.5,
        profit_factor=2.0,
        sample_size=500,
        years_tested=5,
    )

    assert (
        strong.statistical_score
        >
        weak.statistical_score
    )

    assert (
        strong.robustness_score
        >
        weak.robustness_score
    )

    assert (
        strong.economic_score
        >
        weak.economic_score
    )

    assert (
        strong.reliability_score
        >
        weak.reliability_score
    )
