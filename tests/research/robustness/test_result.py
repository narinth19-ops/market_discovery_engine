from src.research.robustness.result import (
    RobustnessResult,
)


def test_robustness_result_supports_metrics():

    result = RobustnessResult(
        candidate="session=London",
        years_tested=7,
        survival_rate=0.71,
        performance_std=0.15,
        robustness_score=0.80,
    )

    assert result.candidate == "session=London"

    assert result.years_tested == 7

    assert result.survival_rate == 0.71

    assert result.performance_std == 0.15

    assert result.robustness_score == 0.80
