import pandas as pd

from src.research.robustness.report import (
    RobustnessReport,
)


class StubValidator:

    def validate(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:

        output = df.copy()

        output["is_robust"] = True

        return output


def test_report_uses_validator():

    report = RobustnessReport(
        validator=StubValidator(),
    )

    result = report.build(
        pd.DataFrame(
            {
                "candidate": [
                    "session=London",
                ],
                "years": [
                    5,
                ],
            }
        )
    )

    assert result[
        "is_robust"
    ].tolist() == [
        True,
    ]
