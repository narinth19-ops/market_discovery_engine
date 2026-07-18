from __future__ import annotations

import pandas as pd

from src.research.candidate.forward_report import (
    CandidateForwardReporter,
)


def test_forward_report_keeps_only_forward_years():
    frame = pd.DataFrame(
        [
            {
                "candidate": "a",
                "test_year": 2025,
                "profit_factor": 1.5,
                "mean_r": 0.2,
                "count": 100,
            },
            {
                "candidate": "a",
                "test_year": 2026,
                "profit_factor": 1.1,
                "mean_r": 0.1,
                "count": 50,
            },
        ]
    )

    report = CandidateForwardReporter().build(
        frame,
        forward_years={2026},
    )

    assert report["test_year"].tolist() == [
        2026
    ]


def test_forward_report_does_not_mutate_input():
    frame = pd.DataFrame(
        [
            {
                "candidate": "a",
                "test_year": 2026,
            },
        ]
    )

    original = frame.copy(deep=True)

    CandidateForwardReporter().build(
        frame,
        forward_years={2026},
    )

    pd.testing.assert_frame_equal(
        frame,
        original,
    )


def test_forward_report_requires_columns():
    frame = pd.DataFrame(
        [
            {
                "candidate": "a",
            }
        ]
    )

    try:
        CandidateForwardReporter().build(
            frame,
            forward_years={2026},
        )
    except ValueError as error:
        assert "Missing required forward report columns" in str(error)
    else:
        raise AssertionError(
            "Expected ValueError"
        )
