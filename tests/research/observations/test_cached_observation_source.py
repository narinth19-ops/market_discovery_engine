from __future__ import annotations

import pandas as pd

from src.research.observations.cache import ObservationCache
from src.research.observations.source import CachedObservationSource


def test_cached_observation_source_loads_observation_frame(tmp_path):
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
                "weekday": "Monday",
                "atr_regime": "high",
                "breakout_strength_bucket": "strong",
            }
        ]
    )

    cache = ObservationCache(cache_path)
    cache.save(df)

    source = CachedObservationSource(cache)

    result = source.load()

    pd.testing.assert_frame_equal(result, df)


def test_cached_observation_source_raises_when_cache_missing(tmp_path):
    cache_path = tmp_path / "missing.parquet"

    cache = ObservationCache(cache_path)
    source = CachedObservationSource(cache)

    try:
        source.load()
    except FileNotFoundError as exc:
        assert str(cache_path) in str(exc)
    else:
        raise AssertionError("Expected FileNotFoundError")
