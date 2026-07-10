from __future__ import annotations

import pandas as pd

from src.research.candidate.walk_forward_expansion_adapter import (
    WalkForwardExpansionAdapter,
)


class FakeWalkForward:
    def run(
        self,
        candidate: str,
    ) -> pd.DataFrame:
        return pd.DataFrame(
            {
                "candidate": [candidate],
                "test_year": [2024],
                "count": [20],
                "mean_r": [0.42],
                "win_rate": [0.65],
            }
        )


def test_run_multiple_candidates() -> None:
    adapter = WalkForwardExpansionAdapter(
        FakeWalkForward(),
    )

    candidates = pd.DataFrame(
        {
            "candidate": [
                "A",
                "B",
                "C",
            ]
        }
    )

    result = adapter.run(
        candidates,
    )

    assert len(result) == 3

    assert list(result["candidate"]) == [
        "A",
        "B",
        "C",
    ]

    assert list(result["mean_r"]) == [
        0.42,
        0.42,
        0.42,
    ]
