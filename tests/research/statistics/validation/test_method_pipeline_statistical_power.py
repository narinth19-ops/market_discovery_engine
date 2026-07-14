from src.research.statistics.statistical_power import (
    StatisticalPowerMethod,
)

from src.research.statistics.validation.method_pipeline import (
    NamedStatisticalMethod,
    StatisticalMethodPipeline,
)


def test_pipeline_supports_statistical_power_metric():

    pipeline = StatisticalMethodPipeline(
        methods=(
            NamedStatisticalMethod(
                metric_name="statistical_power",
                calculator=StatisticalPowerMethod(),
            ),
        )
    )

    result = pipeline.run(
        [
            0.2,
            0.3,
            0.1,
            0.4,
            0.5,
        ]
    )

    assert "statistical_power" in result

    assert (
        0.0
        <= result["statistical_power"]
        <= 1.0
    )
