from __future__ import annotations

import os
from datetime import (
    datetime,
    timedelta,
    timezone,
)

import duckdb

from src.datasource.mapping.twelve_data import (
    TwelveDataBarMapper,
)
from src.datasource.twelve_data.client import (
    TwelveDataClient,
)
from src.datasource.twelve_data.http import (
    RequestsHttpTransport,
)
from src.datasource.twelve_data.provider import (
    TwelveDataProvider,
)

from src.datasource.twelve_data.historical_adapter import (
    TwelveDataHistoricalAdapter,
)
from src.datasource.writers.duckdb_writer import (
    DuckDBHistoricalBarWriter,
)

from src.datasource.providers.historical_request import (
    HistoricalDataRequest,
)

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


def build_transport() -> RequestsHttpTransport:
    return RequestsHttpTransport()


def build_client(
    api_key: str,
) -> TwelveDataClient:
    return TwelveDataClient(
        api_key=api_key,
        transport=build_transport(),
    )


def build_provider(
    api_key: str,
) -> TwelveDataProvider:
    return TwelveDataProvider(
        client=build_client(api_key),
        mapper=TwelveDataBarMapper(),
        window_size=None,
        request_delay=timedelta(seconds=1),
    )


def build_adapter(
    api_key: str,
) -> TwelveDataHistoricalAdapter:
    return TwelveDataHistoricalAdapter(
        provider=build_provider(
            api_key
        ),
    )



def build_writer() -> DuckDBHistoricalBarWriter:
    connection = duckdb.connect(
        DATABASE_PATH
    )

    return DuckDBHistoricalBarWriter(
        connection
    )


def ensure_database_ready(
    connection,
) -> None:
    exists = connection.sql(
        """
        SELECT COUNT(*)
        FROM information_schema.tables
        WHERE table_name = 'price_bar'
        """
    ).fetchone()[0]

    if exists == 0:
        raise RuntimeError(
            "price_bar table is missing"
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



def run(
    *,
    api_key: str,
    adapter=None,
    downloader=None,
):
    connection = duckdb.connect(
        DATABASE_PATH
    )

    ensure_database_ready(
        connection
    )

    if adapter is None:
        adapter = build_adapter(
            api_key
        )

    writer = build_writer()

    request = HistoricalDataRequest(
        symbol="XAUUSD",
        interval="1h",
        start_time=datetime(
            2026,
            1,
            1,
            tzinfo=timezone.utc,
        ),
        end_time=datetime(
            2026,
            12,
            31,
            tzinfo=timezone.utc,
        ),
        chunk_size=5000,
    )

    if downloader is None:
        downloader = build_downloader()

    return downloader.run(
        provider=adapter,
        writer=writer,
        request=request,
    )


def main() -> None:
    api_key = os.getenv(
        "TWELVEDATA_API_KEY"
    )

    if not api_key:
        raise RuntimeError(
            "TWELVEDATA_API_KEY not set"
        )

    result = run(
        api_key=api_key,
    )

    print(
        f"Downloaded chunks: {result.chunk_count}"
    )

    print(
        f"Downloaded bars: {result.bar_count}"
    )


if __name__ == "__main__":
    main()
