from src.research.statistics.validation.result import (
    StatisticalValidationResult,
)


def test_result_supports_bootstrap_confidence_interval_metrics():

    result = StatisticalValidationResult(
        candidate="session=London",
        sample_size=100,
        mean_return=0.25,
        p_value=0.01,
        effect_size=0.20,
        adjusted_p_value=0.02,
        is_significant=True,
        methods_applied=[
            "one_sample_edge_test",
            "bootstrap_confidence_interval",
        ],
        bootstrap_ci_lower=0.05,
        bootstrap_ci_upper=0.40,
    )

    assert result.bootstrap_ci_lower == 0.05
    assert result.bootstrap_ci_upper == 0.40
