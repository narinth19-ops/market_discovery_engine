from __future__ import annotations

import pandas as pd

from src.research.candidate.expansion_ranking import (
    ExpansionRanker,
)


def test_rank_filters_non_incremental_edges_and_scores():
    source = pd.DataFrame(
        {
            "candidate": [
                "strong",
                "stability_only",
            ],
            "incremental_classification": [
                "strong_incremental_edge",
                "stability_only",
            ],
            "incremental_edge_score": [
                0.10,
                0.20,
            ],
            "expansion_stability_score": [
                0.9,
                1.0,
            ],
            "expansion_count": [
                1000,
                1000,
            ],
            "sample_ratio": [
                0.8,
                0.8,
            ],
        }
    )

    result = ExpansionRanker().rank_frame(
        source
    )

    assert len(result) == 1
    assert result.iloc[0]["candidate"] == "strong"
