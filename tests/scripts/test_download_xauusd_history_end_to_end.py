from datetime import datetime, timedelta, timezone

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
from src.datasource.download.result import (
    HistoricalDownloadResult,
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


class FakeProvider:
    def iter_bars(self, request):
        yield [
            MarketBar(
                timestamp=request.start_time,
                open=2625.0,
                high=2626.0,
                low=2624.0,
                close=2625.5,
                volume=None,
                provider="fake",
                symbol=request.symbol,
                interval=request.interval,
            )
        ]


def test_end_to_end_download_flow(
    tmp_path,
):
    connection = duckdb.connect(
        ":memory:"
    )

    connection.execute(
        """
        CREATE TABLE price_bar(
            symbol TEXT,
            timeframe TEXT,
            timestamp TIMESTAMP,
            open DOUBLE,
            high DOUBLE,
            low DOUBLE,
            close DOUBLE,
            volume DOUBLE,
            source TEXT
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
        provider=FakeProvider(),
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

    assert result == HistoricalDownloadResult(
        chunk_count=1,
        bar_count=1,
        last_timestamp=datetime(
            2026,
            1,
            1,
            tzinfo=timezone.utc,
        ),
    )

    rows = connection.sql(
        """
        SELECT COUNT(*)
        FROM price_bar
        """
    ).fetchone()[0]

    assert rows == 1

    assert checkpoint.load() == datetime(
        2026,
        1,
        1,
        tzinfo=timezone.utc,
    )
