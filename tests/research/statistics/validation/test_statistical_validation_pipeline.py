import pandas as pd
import pytest

from src.research.statistics.validation.pipeline import (
    StatisticalValidationPipeline,
)
from src.research.statistics.validation.result import (
    StatisticalValidationResult,
)


def test_pipeline_returns_validation_result() -> None:
    results = pd.DataFrame(
        {
            "candidate": [
                "session=asia",
            ],
            "mean_r": [
                0.25,
            ],
        }
    )

    pipeline = StatisticalValidationPipeline()

    validated = pipeline.validate(results)

    assert isinstance(
        validated,
        StatisticalValidationResult,
    )

    assert validated.frame.equals(results)

    assert validated.methods_applied == ()


def test_pipeline_does_not_modify_input_dataframe() -> None:
    results = pd.DataFrame(
        {
            "candidate": [
                "session=asia",
            ],
            "mean_r": [
                0.25,
            ],
        }
    )

    original = results.copy(deep=True)

    pipeline = StatisticalValidationPipeline()

    pipeline.validate(results)

    pd.testing.assert_frame_equal(
        results,
        original,
    )


def test_pipeline_handles_empty_dataframe() -> None:
    results = pd.DataFrame(
        columns=[
            "candidate",
            "mean_r",
        ]
    )

    pipeline = StatisticalValidationPipeline()

    validated = pipeline.validate(results)

    assert isinstance(
        validated,
        StatisticalValidationResult,
    )

    assert validated.frame.empty


def test_pipeline_rejects_missing_required_columns() -> None:
    results = pd.DataFrame(
        {
            "candidate": [
                "session=asia",
            ],
        }
    )

    pipeline = StatisticalValidationPipeline()

    with pytest.raises(ValueError):
        pipeline.validate(results)
