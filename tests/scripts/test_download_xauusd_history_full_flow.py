from datetime import (
    datetime,
    timedelta,
    timezone,
)

import duckdb

from src.datasource.download.checkpoint import (
    FileDownloadCheckpointStore,
)

from src.datasource.download.pipeline import (
    HistoricalDownloadPipeline,
)

from src.datasource.download.resumable import (
    ResumableHistoricalDownload,
)

from src.datasource.providers.historical_request import (
    HistoricalDataRequest,
)

from src.datasource.providers.market_bar import (
    MarketBar,
)

from src.datasource.writers.duckdb_writer import (
    DuckDBHistoricalBarWriter,
)


class StubAdapter:

    def iter_bars(
        self,
        request,
    ):
        yield [
            MarketBar(
                timestamp=request.start_time,
                open=4300.0,
                high=4310.0,
                low=4290.0,
                close=4305.0,
                volume=None,
                provider="stub",
                symbol=request.symbol,
                interval=request.interval,
            )
        ]


def test_full_download_flow_writes_duckdb(tmp_path):

    connection = duckdb.connect(":memory:")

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

    writer = DuckDBHistoricalBarWriter(
        connection
    )

    checkpoint = FileDownloadCheckpointStore(
        tmp_path / "checkpoint"
    )

    downloader = ResumableHistoricalDownload(
        pipeline=HistoricalDownloadPipeline(),
        checkpoint_store=checkpoint,
        window_size=timedelta(days=1),
    )

    result = downloader.run(
        provider=StubAdapter(),
        writer=writer,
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

    assert count == 1
    assert result.bar_count == 1
