from __future__ import annotations

import pandas as pd

from src.research.candidate.walk_forward_expansion_adapter import (
    WalkForwardExpansionAdapter,
)


class FakeWalkForward:
    def __init__(self) -> None:
        self.calls: list[dict[str, object]] = []

    def run(
        self,
        candidate_filter: dict[str, object],
    ) -> pd.DataFrame:
        self.calls.append(candidate_filter)

        return pd.DataFrame(
            {
                "candidate": ["legacy-value"],
                "test_year": [2022],
                "mean_r": [0.25],
                "count": [100],
            }
        )


def test_run_multiple_candidates() -> None:
    candidates = pd.DataFrame(
        {
            "candidate": [
                "session=London__weekday=Monday",
                "session=NewYork__atr_regime=high",
            ],
            "expanded_filter": [
                {
                    "session": "London",
                    "weekday": "Monday",
                },
                {
                    "session": "NewYork",
                    "atr_regime": "high",
                },
            ],
        }
    )

    walk_forward = FakeWalkForward()
    adapter = WalkForwardExpansionAdapter(
        walk_forward=walk_forward,
    )

    result = adapter.run(candidates)

    assert walk_forward.calls == [
        {
            "session": "London",
            "weekday": "Monday",
        },
        {
            "session": "NewYork",
            "atr_regime": "high",
        },
    ]

    assert result["candidate"].tolist() == [
        "session=London__weekday=Monday",
        "session=NewYork__atr_regime=high",
    ]

    assert result["test_year"].tolist() == [
        2022,
        2022,
    ]


def test_run_empty_candidates_returns_empty_frame() -> None:
    candidates = pd.DataFrame(
        columns=[
            "candidate",
            "expanded_filter",
        ]
    )

    adapter = WalkForwardExpansionAdapter(
        walk_forward=FakeWalkForward(),
    )

    result = adapter.run(candidates)

    assert result.empty
