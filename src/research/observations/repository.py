from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd


@dataclass(frozen=True)
class ObservationCacheRepository:
    cache_dir: Path

    def cache_files(self) -> list[Path]:
        return sorted(self.cache_dir.glob("observations_*.parquet"))

    def extract_year(self, cache_path: Path) -> int:
        return int(cache_path.stem.split("_")[-1])

    def load_all(self) -> dict[int, pd.DataFrame]:
        cache_files = self.cache_files()

        if not cache_files:
            raise FileNotFoundError(
                f"No observation cache files found under {self.cache_dir}"
            )

        return {
            self.extract_year(cache_path): pd.read_parquet(cache_path)
            for cache_path in cache_files
        }
