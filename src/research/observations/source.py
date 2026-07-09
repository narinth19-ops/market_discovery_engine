from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.research.observations.cache import ObservationCache


@dataclass(frozen=True)
class CachedObservationSource:
    cache: ObservationCache

    def load(self) -> pd.DataFrame:
        if not self.cache.exists():
            raise FileNotFoundError(
                f"Observation cache does not exist: {self.cache.path}"
            )

        return self.cache.load()
