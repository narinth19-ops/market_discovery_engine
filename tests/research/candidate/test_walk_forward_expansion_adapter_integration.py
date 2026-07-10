from __future__ import annotations

import pandas as pd

from src.research.candidate.walk_forward_expansion_adapter import (
    WalkForwardExpansionAdapter,
)


def test_adapter_runs_real_incremental_walk_forward_for_expansion() -> None:
    candidates = pd.DataFrame(
        {
            "candidate": [
                "session=asia",
            ],
            "expanded_filter": [
                {
                    "session": "asia",
                }
            ],
        }
    )

    observations_by_year = {
        2020: pd.DataFrame(
            {
                "timestamp": pd.to_datetime(
                    [
                        "2020-01-06 01:00:00",
                    ]
                ),
                "outcome_value": [
                    0.50,
                ],
                "outcome_metadata": [
                    {
                        "atr": 10.0,
                    }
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
    ]

    assert result["test_year"].tolist() == [
        2021,
    ]

    assert result["count"].tolist() == [
        1,
    ]

    assert result["mean_r"].tolist() == [
        1.0,
    ]
