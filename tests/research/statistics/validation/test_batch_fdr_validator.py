import pandas as pd
import pytest

from src.research.statistics.validation.batch_fdr_validator import (
    BatchFDRValidator,
)


def test_batch_validator_applies_fdr_correction() -> None:
    results = pd.DataFrame(
        {
            "candidate": [
                "candidate_c",
                "candidate_a",
                "candidate_d",
                "candidate_b",
            ],
            "p_value": [
                0.04,
                0.001,
                0.20,
                0.01,
            ],
        }
    )

    validator = BatchFDRValidator()

    validated = validator.validate(
        results,
        alpha=0.05,
    )

    assert validated["candidate"].tolist() == [
        "candidate_c",
        "candidate_a",
        "candidate_d",
        "candidate_b",
    ]

    assert "fdr_rank" in validated.columns
    assert "fdr_threshold" in validated.columns
    assert "adjusted_p_value" in validated.columns
    assert "is_significant" in validated.columns


def test_batch_validator_does_not_modify_input() -> None:
    results = pd.DataFrame(
        {
            "candidate": [
                "candidate_a",
                "candidate_b",
            ],
            "p_value": [
                0.01,
                0.20,
            ],
        }
    )

    original = results.copy(deep=True)

    validator = BatchFDRValidator()

    validator.validate(results)

    pd.testing.assert_frame_equal(
        results,
        original,
    )


def test_batch_validator_handles_empty_dataframe() -> None:
    results = pd.DataFrame(
        columns=[
            "candidate",
            "p_value",
        ]
    )

    validator = BatchFDRValidator()

    validated = validator.validate(results)

    assert validated.empty

    assert "fdr_rank" in validated.columns
    assert "adjusted_p_value" in validated.columns


def test_batch_validator_rejects_missing_columns() -> None:
    results = pd.DataFrame(
        {
            "candidate": [
                "candidate_a",
            ],
        }
    )

    validator = BatchFDRValidator()

    with pytest.raises(ValueError):
        validator.validate(results)


def test_batch_validator_rejects_invalid_alpha() -> None:
    results = pd.DataFrame(
        {
            "candidate": [
                "candidate_a",
            ],
            "p_value": [
                0.01,
            ],
        }
    )

    validator = BatchFDRValidator()

    with pytest.raises(ValueError):
        validator.validate(
            results,
            alpha=0,
        )


def test_batch_validator_is_stateless() -> None:
    validator = BatchFDRValidator()

    assert vars(validator) == {}
