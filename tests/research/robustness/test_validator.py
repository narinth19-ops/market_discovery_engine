import pandas as pd

from src.research.robustness.validator import (
    RobustnessValidator,
)


def test_validator_marks_robust_candidate():

    summary = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
            "years": [
                5,
            ],
            "mean_r": [
                0.25,
            ],
            "mean_r_std": [
                0.10,
            ],
            "robustness_score": [
                1.25,
            ],
        }
    )

    result = RobustnessValidator().validate(
        summary
    )

    assert result[
        "is_robust"
    ].tolist() == [
        True,
    ]

    assert result[
        "survival_rate"
    ].tolist() == [
        1.0,
    ]

    assert (
        result[
            "robustness_reason"
        ].iloc[0]
        == "passed"
    )
