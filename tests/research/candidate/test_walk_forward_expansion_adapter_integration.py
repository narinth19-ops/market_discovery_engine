from __future__ import annotations

import pandas as pd

from src.research.candidate.walk_forward_expansion_adapter import (
    WalkForwardExpansionAdapter,
)


class SpyIncrementalWalkForward:
    def __init__(self) -> None:
        self.calls: list[dict[str, object]] = []

    def run(
        self,
        candidate_filter: dict[str, object],
    ) -> pd.DataFrame:
        self.calls.append(candidate_filter)

        return pd.DataFrame(
            {
                "test_year": [2022],
                "mean_r": [0.25],
                "count": [120],
            }
        )


def test_adapter_runs_incremental_walk_forward_for_each_expansion() -> None:
    candidates = pd.DataFrame(
        {
            "candidate": [
                "session=London__weekday=Monday__atr_regime=high",
            ],
            "expanded_filter": [
                {
                    "session": "London",
                    "weekday": "Monday",
                    "atr_regime": "high",
                }
            ],
        }
    )

    walk_forward = SpyIncrementalWalkForward()

    adapter = WalkForwardExpansionAdapter(
        walk_forward=walk_forward,
    )

    result = adapter.run(
        candidates=candidates,
    )

    assert walk_forward.calls == [
        {
            "session": "London",
            "weekday": "Monday",
            "atr_regime": "high",
        }
    ]

    expected = pd.DataFrame(
        {
            "candidate": [
                "session=London__weekday=Monday__atr_regime=high",
            ],
            "test_year": [2022],
            "mean_r": [0.25],
            "count": [120],
        }
    )

    pd.testing.assert_frame_equal(
        result.reset_index(drop=True),
        expected,
    )
