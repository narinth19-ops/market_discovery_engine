import os

import duckdb

from datetime import (
    datetime,
    timezone,
    timedelta,
)

from src.datasource.download.pipeline import (
    HistoricalDownloadPipeline,
)

from src.datasource.download.resumable import (
    ResumableHistoricalDownload,
)

from src.datasource.download.checkpoint import (
    FileDownloadCheckpointStore,
)

from src.datasource.providers.historical_request import (
    HistoricalDataRequest,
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

from src.datasource.mapping.twelve_data import (
    TwelveDataBarMapper,
)

from src.datasource.writers.duckdb_writer import (
    DuckDBHistoricalBarWriter,
)


def test_twelvedata_download_smoke(tmp_path):

    api_key = os.environ.get(
        "TWELVEDATA_API_KEY"
    )

    if not api_key:
        return

    connection = duckdb.connect(
        ":memory:"
    )

    connection.execute(
        """
        CREATE TABLE price_bar(
            symbol VARCHAR,
            timeframe VARCHAR,
            timestamp TIMESTAMP,
            open DOUBLE,
            high DOUBLE,
            low DOUBLE,
            close DOUBLE,
            volume DOUBLE,
            source VARCHAR
        )
        """
    )

    provider = TwelveDataProvider(
        client=TwelveDataClient(
            api_key=api_key,
            transport=RequestsHttpTransport(),
        ),
        mapper=TwelveDataBarMapper(),
        window_size=timedelta(days=30),
    )

    adapter = TwelveDataHistoricalAdapter(
        provider=provider,
    )

    downloader = ResumableHistoricalDownload(
        pipeline=HistoricalDownloadPipeline(),
        checkpoint_store=FileDownloadCheckpointStore(
            tmp_path / "checkpoint"
        ),
        window_size=timedelta(days=30),
    )

    result = downloader.run(
        provider=adapter,
        writer=DuckDBHistoricalBarWriter(
            connection
        ),
        request=HistoricalDataRequest(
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
                1,
                2,
                tzinfo=timezone.utc,
            ),
            chunk_size=5000,
        ),
    )

    count = connection.sql(
        """
        SELECT COUNT(*)
        FROM price_bar
        """
    ).fetchone()[0]

    assert count > 0
    assert result.bar_count == count
