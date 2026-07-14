import pandas as pd

from src.research.robustness.validator import (
    RobustnessValidator,
)


def test_validator_handles_empty_summary():

    summary = pd.DataFrame(
        columns=[
            "candidate",
            "years",
        ]
    )

    result = RobustnessValidator().validate(
        summary
    )

    assert result.empty

    assert "is_robust" in result.columns

    assert "survival_rate" in result.columns

    assert "robustness_reason" in result.columns
