from __future__ import annotations

import pandas as pd

from src.research.candidate.walk_forward_expansion_adapter import (
    WalkForwardExpansionAdapter,
)


def test_run_multiple_candidates() -> None:
    candidates = pd.DataFrame(
        {
            "candidate": [
                "session=asia",
                "session=london",
            ],
            "expanded_filter": [
                {
                    "session": "asia",
                },
                {
                    "session": "london",
                },
            ],
        }
    )

    observations_by_year = {
        2020: pd.DataFrame(
            {
                "timestamp": pd.to_datetime(
                    [
                        "2020-01-06 01:00:00",
                        "2020-01-06 09:00:00",
                    ]
                ),
                "outcome_value": [
                    0.50,
                    0.50,
                ],
                "outcome_metadata": [
                    {
                        "atr": 10.0,
                    },
                    {
                        "atr": 10.0,
                    },
                ],
            }
        ),
        2021: pd.DataFrame(
            {
                "timestamp": pd.to_datetime(
                    [
                        "2021-01-04 01:00:00",
                        "2021-01-04 09:00:00",
                    ]
                ),
                "outcome_value": [
                    1.0,
                    -1.0,
                ],
                "outcome_metadata": [
                    {
                        "atr": 11.0,
                    },
                    {
                        "atr": 12.0,
                    },
                ],
            }
        ),
    }

    adapter = WalkForwardExpansionAdapter()

    result = adapter.run(
        candidates=candidates,
        observations_by_year=observations_by_year,
    )

    assert result["candidate"].tolist() == [
        "session=asia",
        "session=london",
    ]

    assert result["count"].tolist() == [
        1,
        1,
    ]

    assert result["mean_r"].tolist() == [
        1.0,
        -1.0,
    ]


def test_run_empty_candidates_returns_empty_frame() -> None:
    candidates = pd.DataFrame(
        columns=[
            "candidate",
            "expanded_filter",
        ]
    )

    adapter = WalkForwardExpansionAdapter()

    result = adapter.run(
        candidates=candidates,
        observations_by_year={},
    )

    assert result.empty
