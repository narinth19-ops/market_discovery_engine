from __future__ import annotations

from pathlib import Path
import sys
import gc

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.run_candidate_discovery import (
    DATA_ROOT,
    load_year_csv,
    build_pipeline,
)
from src.research.observations.yearly_cache_builder import YearlyObservationCacheBuilder


CACHE_DIR = Path("data/cache/observations")


def main() -> None:
    csv_files = sorted(DATA_ROOT.glob("xauusd_*/DAT_ASCII_XAUUSD_M1_*.csv"))

    if not csv_files:
        raise FileNotFoundError(
            "No yearly XAUUSD CSV files found under data/unzipped/xauusd_*/"
        )

    builder = YearlyObservationCacheBuilder(
        cache_dir=CACHE_DIR,
        market_data_loader=load_year_csv,
        pipeline_factory=build_pipeline,
    )

    print(f"Building observation cache for {len(csv_files)} files")

    for csv_path in csv_files:
        year = builder.extract_year(csv_path)

        print(f"Processing {year}: {csv_path}")

        observations = builder.build_for_csv(csv_path)

        cache_path = builder.cache_path_for_year(year)

        print(f"  Saved: {cache_path}")
        print(f"  Rows: {len(observations):,}")

        del observations
        gc.collect()

    print("Observation cache build complete")


if __name__ == "__main__":
    main()
