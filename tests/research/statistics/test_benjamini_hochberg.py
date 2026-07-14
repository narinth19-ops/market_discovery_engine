import pandas as pd
import pytest

from src.research.statistics.benjamini_hochberg import (
    BenjaminiHochbergCorrection,
)


def test_correct_calculates_bh_statistics_and_preserves_row_order() -> None:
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

    correction = BenjaminiHochbergCorrection()

    corrected = correction.correct(
        results,
        alpha=0.05,
    )

    assert corrected["candidate"].tolist() == [
        "candidate_c",
        "candidate_a",
        "candidate_d",
        "candidate_b",
    ]

    assert corrected["fdr_rank"].tolist() == [
        3,
        1,
        4,
        2,
    ]

    assert corrected["fdr_threshold"].tolist() == pytest.approx(
        [
            0.0375,
            0.0125,
            0.05,
            0.025,
        ]
    )

    assert corrected["adjusted_p_value"].tolist() == pytest.approx(
        [
            0.05333333333333334,
            0.004,
            0.20,
            0.02,
        ]
    )

    assert corrected["is_significant"].tolist() == [
        False,
        True,
        False,
        True,
    ]


def test_correct_uses_bh_step_up_decision_rule() -> None:
    results = pd.DataFrame(
        {
            "p_value": [
                0.01,
                0.03,
                0.031,
                0.20,
            ],
        }
    )

    correction = BenjaminiHochbergCorrection()

    corrected = correction.correct(
        results,
        alpha=0.05,
    )

    assert corrected["is_significant"].tolist() == [
        True,
        True,
        True,
        False,
    ]


def test_correct_does_not_modify_input_dataframe() -> None:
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

    correction = BenjaminiHochbergCorrection()

    correction.correct(results)

    pd.testing.assert_frame_equal(
        results,
        original,
    )
