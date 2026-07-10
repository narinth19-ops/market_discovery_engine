from __future__ import annotations

import pandas as pd

from src.research.candidate.expansion_discovery_pipeline import (
    ExpansionDiscoveryPipeline,
)


class SpyWalkForwardExpansionAdapter:
    def __init__(self) -> None:
        self.received_candidates: pd.DataFrame | None = None
        self.received_observations_by_year: (
            dict[int, pd.DataFrame] | None
        ) = None

    def run(
        self,
        candidates: pd.DataFrame,
        observations_by_year: dict[int, pd.DataFrame],
    ) -> pd.DataFrame:
        self.received_candidates = candidates.copy()
        self.received_observations_by_year = (
            observations_by_year
        )

        return pd.DataFrame(
            {
                "candidate": [
                    (
                        "session=London"
                        "__weekday=Monday"
                        "__atr_regime=high"
                        "__breakout_strength_bucket=Q4"
                    ),
                ],
                "test_year": [
                    2024,
                ],
                "count": [
                    25,
                ],
                "mean_r": [
                    0.30,
                ],
                "win_rate": [
                    0.60,
                ],
            }
        )


def test_run_delegates_to_real_walk_forward_adapter() -> None:
    expansions = pd.DataFrame(
        {
            "candidate": [
                (
                    "session=London"
                    "__weekday=Monday"
                    "__atr_regime=high"
                    "__breakout_strength_bucket=Q4"
                ),
            ],
            "expanded_filter": [
                {
                    "session": "London",
                    "weekday": "Monday",
                    "atr_regime": "high",
                    "breakout_strength_bucket": "Q4",
                }
            ],
            "base_candidate": [
                (
                    "session=London"
                    "__weekday=Monday"
                    "__atr_regime=high"
                ),
            ],
            "added_dimension": [
                "breakout_strength_bucket",
            ],
            "added_value": [
                "Q4",
            ],
        }
    )

    observations_by_year = {
        2023: pd.DataFrame(
            {
                "timestamp": pd.to_datetime(
                    [
                        "2023-01-02 10:00:00",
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
        2024: pd.DataFrame(
            {
                "timestamp": pd.to_datetime(
                    [
                        "2024-01-02 10:00:00",
                    ]
                ),
                "outcome_value": [
                    1.0,
                ],
                "outcome_metadata": [
                    {
                        "atr": 11.0,
                    }
                ],
            }
        ),
    }

    adapter = SpyWalkForwardExpansionAdapter()

    pipeline = ExpansionDiscoveryPipeline(
        walk_forward_adapter=adapter,
    )

    result = pipeline.run(
        expansions=expansions,
        observations_by_year=observations_by_year,
    )

    assert adapter.received_candidates is not None

    pd.testing.assert_frame_equal(
        adapter.received_candidates,
        expansions,
    )

    assert (
        adapter.received_observations_by_year
        is observations_by_year
    )

    assert result.loc[0, "base_candidate"] == (
        "session=London"
        "__weekday=Monday"
        "__atr_regime=high"
    )

    assert result.loc[0, "added_dimension"] == (
        "breakout_strength_bucket"
    )

    assert result.loc[0, "added_value"] == "Q4"
