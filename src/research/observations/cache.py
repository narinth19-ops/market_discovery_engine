from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd


@dataclass(frozen=True)
class ObservationCache:
    path: Path

    def exists(self) -> bool:
        return self.path.exists()

    def save(self, observations: pd.DataFrame) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        observations.to_parquet(self.path, index=False)

    def load(self) -> pd.DataFrame:
        return pd.read_parquet(self.path)
