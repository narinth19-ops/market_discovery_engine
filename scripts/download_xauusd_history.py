from __future__ import annotations

import os
from datetime import timedelta

import duckdb

from src.datasource.download.resumable import (
    ResumableHistoricalDownload,
)
from src.datasource.download.pipeline import (
    HistoricalDownloadPipeline,
)
from src.datasource.download.checkpoint import (
    FileDownloadCheckpointStore,
)


DATABASE_PATH = (
    "database/market.duckdb"
)

CHECKPOINT_PATH = (
    "data/checkpoints/xauusd_2026.checkpoint"
)


def build_downloader() -> ResumableHistoricalDownload:
    connection = duckdb.connect(
        DATABASE_PATH
    )

    pipeline = HistoricalDownloadPipeline()

    checkpoint_store = (
        FileDownloadCheckpointStore(
            CHECKPOINT_PATH
        )
    )

    return ResumableHistoricalDownload(
        pipeline=pipeline,
        checkpoint_store=checkpoint_store,
        window_size=timedelta(
            days=30
        ),
    )


def main() -> None:
    api_key = os.getenv(
        "TWELVEDATA_API_KEY"
    )

    if not api_key:
        raise RuntimeError(
            "TWELVEDATA_API_KEY not set"
        )

    downloader = build_downloader()

    print(
        "Downloader ready"
    )


if __name__ == "__main__":
    main()
