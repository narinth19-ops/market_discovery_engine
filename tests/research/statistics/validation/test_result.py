import pandas as pd

from src.research.statistics.validation.result import (
    StatisticalValidationResult,
)


def test_result_supports_pipeline_frame_output() -> None:
    frame = pd.DataFrame(
        {
            "candidate": [
                "test",
            ],
        }
    )

    result = StatisticalValidationResult(
        frame=frame,
        methods_applied=(),
    )

    assert result.frame.equals(frame)


def test_result_supports_candidate_validation_output() -> None:
    result = StatisticalValidationResult(
        candidate="session=asia",
        p_value=0.01,
        adjusted_p_value=None,
        is_significant=None,
        methods_applied=(
            "one_sample_edge_test",
        ),
    )

    assert result.candidate == "session=asia"
    assert result.p_value == 0.01


def test_result_supports_validation_distribution_metrics() -> None:
    result = StatisticalValidationResult(
        candidate="session=London",
        sample_size=120,
        mean_return=0.15,
        effect_size=0.35,
        p_value=0.01,
        adjusted_p_value=None,
        is_significant=None,
        methods_applied=(
            "one_sample_edge_test",
        ),
    )

    assert result.sample_size == 120
    assert result.mean_return == 0.15
    assert result.effect_size == 0.35
