from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from src.research.observations.cache import ObservationCache
from src.research.observations.cache_pipeline import ObservationCachePipeline
from src.research.observations.service import ObservationService


@dataclass(frozen=True)
class YearlyObservationCacheBuilder:
    cache_dir: Path
    market_data_loader: Callable[[Path], pd.DataFrame]
    pipeline_factory: Callable[[], object]

    def extract_year(self, csv_path: Path) -> int:
        return int(csv_path.stem.split("_")[-1])

    def cache_path_for_year(self, year: int) -> Path:
        return self.cache_dir / f"observations_{year}.parquet"

    def build_for_csv(self, csv_path: Path) -> pd.DataFrame:
        year = self.extract_year(csv_path)
        feature_frame = self.market_data_loader(csv_path)

        cache = ObservationCache(self.cache_path_for_year(year))
        observation_service = ObservationService(
            signal_pipeline=self.pipeline_factory()
        )

        cache_pipeline = ObservationCachePipeline(
            cache=cache,
            observation_service=observation_service,
        )

        return cache_pipeline.build(feature_frame)
