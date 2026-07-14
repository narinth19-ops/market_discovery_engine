import pandas as pd
import pytest

from src.research.robustness.validator import (
    RobustnessValidator,
)


def test_validate_candidate_rejects_missing_candidate():

    row = pd.Series(
        {
            "years": 5,
        }
    )

    with pytest.raises(KeyError):
        RobustnessValidator().validate_candidate(
            row
        )


def test_validate_candidate_rejects_missing_years():

    row = pd.Series(
        {
            "candidate": "session=London",
        }
    )

    with pytest.raises(KeyError):
        RobustnessValidator().validate_candidate(
            row
        )
