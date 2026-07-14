import pandas as pd

from src.research.candidate.interaction_survival_analyzer import (
    InteractionSurvivalAnalyzer,
)

from src.research.robustness.validator import (
    RobustnessValidator,
)


def test_survival_summary_can_be_validated():

    observations = pd.DataFrame(
        {
            "candidate": [
                "session=London",
                "session=London",
                "session=London",
            ],
            "test_year": [
                2022,
                2023,
                2024,
            ],
            "mean_r": [
                0.2,
                0.3,
                0.1,
            ],
            "profit_factor": [
                1.2,
                1.4,
                1.1,
            ],
        }
    )

    summary = InteractionSurvivalAnalyzer().summarize(
        observations
    )

    result = RobustnessValidator().validate(
        summary
    )

    assert result[
        "candidate"
    ].tolist() == [
        "session=London",
    ]

    assert result[
        "is_robust"
    ].tolist() == [
        True,
    ]
