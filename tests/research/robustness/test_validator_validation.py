import pandas as pd
import pytest

from src.research.robustness.validator import (
    RobustnessValidator,
)


def test_validator_rejects_missing_columns():

    summary = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
        }
    )

    with pytest.raises(ValueError):
        RobustnessValidator().validate(
            summary
        )


def test_validator_rejects_invalid_minimum_years():

    with pytest.raises(ValueError):
        RobustnessValidator(
            minimum_years=0,
        )
