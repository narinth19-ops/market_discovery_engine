import pandas as pd

from src.research.statistics.validation.candidate_validator import (
    CandidateStatisticalValidator,
)


def test_default_pipeline_produces_statistical_power():

    result = CandidateStatisticalValidator().validate(
        candidate="session=London",
        outcomes=pd.Series(
            [
                0.1,
                0.2,
                0.3,
                0.4,
                0.5,
            ]
        ),
    )

    assert result.statistical_power is not None

    assert (
        0.0
        <= result.statistical_power
        <= 1.0
    )
