from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import pandas as pd

from src.research.observations.cache import ObservationCache


class ObservationFrameBuilder(Protocol):
    def build(self, feature_frame: pd.DataFrame) -> pd.DataFrame:
        ...


@dataclass(frozen=True)
class ObservationCachePipeline:
    cache: ObservationCache
    observation_service: ObservationFrameBuilder

    def build(self, feature_frame: pd.DataFrame) -> pd.DataFrame:
        observations = self.observation_service.build(feature_frame)
        self.cache.save(observations)
        return observations
