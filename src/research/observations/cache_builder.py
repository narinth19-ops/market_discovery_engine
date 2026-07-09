from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

import pandas as pd

from src.research.observations.cache import ObservationCache


class ObservationFrameConvertible(Protocol):
    def to_frame(self) -> pd.DataFrame:
        ...


@dataclass(frozen=True)
class ObservationCacheBuilder:
    cache: ObservationCache
    observation_factory: Callable[[], ObservationFrameConvertible]

    def build(self) -> pd.DataFrame:
        observations = self.observation_factory()
        frame = observations.to_frame()

        self.cache.save(frame)

        return frame
