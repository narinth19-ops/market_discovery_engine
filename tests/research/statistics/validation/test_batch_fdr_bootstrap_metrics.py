import pandas as pd

from src.research.statistics.validation.batch_fdr_validator import (
    BatchFDRValidator,
)


def test_batch_fdr_validator_preserves_bootstrap_metrics():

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
            "bootstrap_ci_lower": [
                0.05,
                -0.10,
            ],
            "bootstrap_ci_upper": [
                0.40,
                0.15,
            ],
        }
    )

    validated = BatchFDRValidator().validate(
        results,
        alpha=0.05,
    )

    assert validated[
        "bootstrap_ci_lower"
    ].tolist() == [
        0.05,
        -0.10,
    ]

    assert validated[
        "bootstrap_ci_upper"
    ].tolist() == [
        0.40,
        0.15,
    ]

    assert "adjusted_p_value" in validated.columns
    assert "is_significant" in validated.columns
