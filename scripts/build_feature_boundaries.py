from __future__ import annotations

import gc
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.datasource.histdata_market_reader import (
    read_histdata_market_frame,
)
from src.features.pipeline import FeaturePipeline
from src.features.streaming_quantile_estimator import (
    StreamingQuantileEstimator,
)
from src.research.artifacts.boundary_builder import (
    FeatureBoundaryBuilder,
)
from src.research.artifacts.boundary_store import (
    BoundaryStore,
)


DATA_ROOT = Path("data/unzipped")
FEATURE_CONFIG_PATH = Path(
    "configs/features.yaml"
)

BOUNDARY_DIR = Path(
    "data/cache/boundaries"
)

FEATURE_NAME = (
    "parkinson_volatility_20"
)

FEATURE_COLUMN = (
    "parkinson_volatility_20"
)

TRAINING_YEARS = tuple(
    range(2015, 2025)
)

QUANTILES = (
    0.25,
    0.50,
    0.75,
)

SAMPLE_SIZE = 100_000


def build_boundary_builder() -> FeatureBoundaryBuilder:
    estimator = StreamingQuantileEstimator(
        quantiles=QUANTILES,
        sample_size=SAMPLE_SIZE,
        seed=42,
    )

    return FeatureBoundaryBuilder(
        estimator=estimator,
        feature_name=FEATURE_NAME,
        feature_column=FEATURE_COLUMN,
    )


def build_feature_pipeline() -> FeaturePipeline:
    return FeaturePipeline.from_config(
        FEATURE_CONFIG_PATH
    )


def build_boundary_store() -> BoundaryStore:
    return BoundaryStore()


def build_boundaries():
    builder = build_boundary_builder()

    pipeline = build_feature_pipeline()

    for year in TRAINING_YEARS:
        csv_path = (
            DATA_ROOT
            / f"xauusd_{year}"
            / f"DAT_ASCII_XAUUSD_M1_{year}.csv"
        )

        frame = read_histdata_market_frame(
            csv_path
        )

        frame = pipeline.transform(
            frame
        )

        builder.update(
            frame
        )

        del frame
        gc.collect()

    artifact = builder.build(
        training_years=TRAINING_YEARS,
    )

    output_path = (
        BOUNDARY_DIR
        / f"{FEATURE_NAME}.json"
    )

    store = build_boundary_store()

    store.save(
        artifact,
        output_path,
    )

    return artifact


def main():
    artifact = build_boundaries()

    print(
        f"Built boundary artifact: "
        f"{artifact.feature_name}"
    )


if __name__ == "__main__":
    main()
