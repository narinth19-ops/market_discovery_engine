from __future__ import annotations

import pandas as pd

from src.research.candidate.ranking import (
    CandidateRanker,
)


def test_rank_frame_counts_profitable_years_once_per_year() -> None:
    results = pd.DataFrame(
        [
            {
                "candidate": "candidate_a",
                "profit_factor": 1.10,
                "mean_r": 0.1,
                "count": 100,
                "test_year": 2020,
            },
            {
                "candidate": "candidate_a",
                "profit_factor": 1.10,
                "mean_r": 0.1,
                "count": 100,
                "test_year": 2020,
            },
            {
                "candidate": "candidate_a",
                "profit_factor": 0.90,
                "mean_r": -0.1,
                "count": 100,
                "test_year": 2021,
            },
        ]
    )

    ranked = CandidateRanker().rank_frame(results)

    row = ranked.iloc[0]

    assert row["years_tested"] == 2
    assert row["profitable_years"] == 1
    assert row["consistency"] == 0.5
