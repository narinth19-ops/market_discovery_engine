import pandas as pd

from src.research.statistics.validation.batch_fdr_validator import (
    BatchFDRValidator,
)


def test_batch_fdr_validator_preserves_statistical_power():

    results = pd.DataFrame(
        {
            "candidate": [
                "session=London",
                "session=Asia",
            ],
            "p_value": [
                0.01,
                0.20,
            ],
            "statistical_power": [
                0.85,
                0.40,
            ],
        }
    )

    validated = BatchFDRValidator().validate(
        results,
        alpha=0.05,
    )

    assert validated[
        "statistical_power"
    ].tolist() == [
        0.85,
        0.40,
    ]

    assert "adjusted_p_value" in validated.columns
    assert "is_significant" in validated.columns
