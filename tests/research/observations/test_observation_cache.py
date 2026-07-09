from __future__ import annotations

import pandas as pd

from src.research.observations.cache import ObservationCache


def test_observation_cache_save_and_load(tmp_path):
    cache_path = tmp_path / "observations.parquet"

    df = pd.DataFrame(
        [
            {
                "timestamp": pd.Timestamp("2024-01-01 00:00:00"),
                "signal_name": "breakout",
                "direction": "long",
                "outcome_value": 1.5,
                "horizon": 12,
                "session": "London",
                "weekday": "Monday",
                "atr_regime": "high",
                "breakout_strength_bucket": "strong",
            }
        ]
    )

    cache = ObservationCache(cache_path)

    assert not cache.exists()

    cache.save(df)

    assert cache.exists()

    loaded = cache.load()

    pd.testing.assert_frame_equal(loaded, df)


def test_observation_cache_creates_parent_directory(tmp_path):
    cache_path = tmp_path / "nested" / "cache" / "observations.parquet"

    df = pd.DataFrame(
        [
            {
                "timestamp": pd.Timestamp("2024-01-01 00:00:00"),
                "signal_name": "breakout",
                "direction": "long",
                "outcome_value": 1.0,
                "horizon": 12,
            }
        ]
    )

    cache = ObservationCache(cache_path)

    cache.save(df)

    assert cache_path.exists()
