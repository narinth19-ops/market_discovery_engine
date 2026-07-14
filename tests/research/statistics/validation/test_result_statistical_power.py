from src.research.statistics.validation.result import (
    StatisticalValidationResult,
)


def test_result_supports_statistical_power():

    result = StatisticalValidationResult(
        candidate="session=London",
        sample_size=100,
        mean_return=0.2,
        p_value=0.01,
        effect_size=0.3,
        statistical_power=0.85,
        methods_applied=(
            "statistical_power",
        ),
    )

    assert result.statistical_power == 0.85
