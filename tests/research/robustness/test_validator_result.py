import pandas as pd

from src.research.robustness.result import (
    RobustnessResult,
)

from src.research.robustness.validator import (
    RobustnessValidator,
)


def test_validator_returns_robustness_result():

    summary = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
            "years": [
                5,
            ],
        }
    )

    result = RobustnessValidator().validate_candidate(
        summary.iloc[0]
    )

    assert isinstance(
        result,
        RobustnessResult,
    )

    assert result.candidate == (
        "session=London"
    )
