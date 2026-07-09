from __future__ import annotations

import pandas as pd

from src.research.observations.cache import ObservationCache
from src.research.observations.cache_builder import ObservationCacheBuilder


class FakeObservationDataset:
    def __init__(self, df: pd.DataFrame):
        self.df = df

    def to_frame(self) -> pd.DataFrame:
        return self.df


def test_observation_cache_builder_builds_and_saves_cache(tmp_path):
    cache_path = tmp_path / "observations.parquet"

    df = pd.DataFrame(
        [
            {
                "timestamp": pd.Timestamp("2024-01-01"),
                "signal_name": "breakout",
                "direction": "long",
                "outcome_value": 1.0,
                "horizon": 12,
                "session": "London",
            }
        ]
    )

    cache = ObservationCache(cache_path)

    builder = ObservationCacheBuilder(
        cache=cache,
        observation_factory=lambda: FakeObservationDataset(df),
    )

    result = builder.build()

    assert cache.exists()

    loaded = cache.load()

    pd.testing.assert_frame_equal(result, df)
    pd.testing.assert_frame_equal(loaded, df)


def test_observation_cache_builder_can_overwrite_existing_cache(tmp_path):
    cache_path = tmp_path / "observations.parquet"
    cache = ObservationCache(cache_path)

    old_df = pd.DataFrame(
        [
            {
                "timestamp": pd.Timestamp("2024-01-01"),
                "signal_name": "breakout",
                "direction": "long",
                "outcome_value": -1.0,
                "horizon": 12,
            }
        ]
    )

    new_df = pd.DataFrame(
        [
            {
                "timestamp": pd.Timestamp("2024-01-02"),
                "signal_name": "breakout",
                "direction": "long",
                "outcome_value": 2.0,
                "horizon": 12,
            }
        ]
    )

    cache.save(old_df)

    builder = ObservationCacheBuilder(
        cache=cache,
        observation_factory=lambda: FakeObservationDataset(new_df),
    )

    result = builder.build()

    loaded = cache.load()

    pd.testing.assert_frame_equal(result, new_df)
    pd.testing.assert_frame_equal(loaded, new_df)
