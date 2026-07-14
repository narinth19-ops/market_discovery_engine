import pandas as pd
import pytest

from src.research.robustness.validator import (
    RobustnessValidator,
)


def test_validator_rejects_negative_years():

    summary = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
            "years": [
                -1,
            ],
        }
    )

    with pytest.raises(ValueError):
        RobustnessValidator().validate(
            summary
        )
