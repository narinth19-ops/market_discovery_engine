from __future__ import annotations

import pandas as pd

from src.research.candidate.ranking import (
    CandidateRanker,
)


def test_rank_frame_excludes_partial_forward_years():
    results = pd.DataFrame(
        [
            {
                "candidate": "session_asia",
                "profit_factor": 1.5,
                "mean_r": 0.2,
                "count": 100,
                "test_year": 2025,
            },
            {
                "candidate": "session_asia",
                "profit_factor": 1.2,
                "mean_r": 0.1,
                "count": 50,
                "test_year": 2026,
            },
        ]
    )

    ranked = CandidateRanker().rank_frame(
        results,
        excluded_years={2026},
    )

    row = ranked.iloc[0]

    assert row["years_tested"] == 1
    assert row["total_trades"] == 100
