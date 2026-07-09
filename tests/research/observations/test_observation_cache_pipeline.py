from __future__ import annotations

import pandas as pd

from src.research.observations.cache import ObservationCache
from src.research.observations.cache_pipeline import ObservationCachePipeline


class FakeObservationService:
    def __init__(self, frame: pd.DataFrame):
        self.frame = frame
        self.called = False

    def build(self, feature_frame: pd.DataFrame) -> pd.DataFrame:
        self.called = True
        return self.frame


def test_observation_cache_pipeline_builds_and_saves_cache(tmp_path):
    cache_path = tmp_path / "observations.parquet"

    feature_frame = pd.DataFrame(
        [
            {
                "close": 2000.0,
                "high": 2001.0,
            }
        ]
    )

    observation_frame = pd.DataFrame(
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
    service = FakeObservationService(observation_frame)

    pipeline = ObservationCachePipeline(
        cache=cache,
        observation_service=service,
    )

    result = pipeline.build(feature_frame)

    assert service.called
    assert cache.exists()

    loaded = cache.load()

    pd.testing.assert_frame_equal(result, observation_frame)
    pd.testing.assert_frame_equal(loaded, observation_frame)
