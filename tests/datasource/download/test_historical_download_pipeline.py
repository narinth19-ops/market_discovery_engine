from collections.abc import Iterator
from datetime import datetime, timezone

from src.datasource.download.pipeline import (
    HistoricalDownloadPipeline,
)
from src.datasource.providers.historical_request import (
    HistoricalDataRequest,
)
from src.datasource.providers.market_bar import MarketBar


class StubMarketDataProvider:
    def iter_bars(
        self,
        request: HistoricalDataRequest,
    ) -> Iterator[list[MarketBar]]:
        yield [
            MarketBar(
                timestamp=request.start_time,
                open=2625.0,
                high=2626.0,
                low=2624.0,
                close=2625.5,
                volume=None,
                provider="stub",
                symbol=request.symbol,
                interval=request.interval,
            )
        ]

        yield [
            MarketBar(
                timestamp=request.end_time,
                open=2625.5,
                high=2627.0,
                low=2625.0,
                close=2626.5,
                volume=None,
                provider="stub",
                symbol=request.symbol,
                interval=request.interval,
            )
        ]


class SpyHistoricalBarWriter:
    def __init__(self) -> None:
        self.written_chunks: list[list[MarketBar]] = []

    def write_bars(
        self,
        bars: list[MarketBar],
    ) -> None:
        self.written_chunks.append(bars)


def test_pipeline_streams_provider_chunks_to_writer() -> None:
    request = HistoricalDataRequest(
        symbol="XAUUSD",
        interval="1min",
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
    )
    provider = StubMarketDataProvider()
    writer = SpyHistoricalBarWriter()
    pipeline = HistoricalDownloadPipeline()

    result = pipeline.run(
        provider=provider,
        writer=writer,
        request=request,
    )

    assert len(writer.written_chunks) == 2
    assert writer.written_chunks[0][0].close == 2625.5
    assert writer.written_chunks[1][0].close == 2626.5
    assert result.chunk_count == 2
    assert result.bar_count == 2


class EmptyChunkMarketDataProvider:
    def iter_bars(
        self,
        request: HistoricalDataRequest,
    ) -> Iterator[list[MarketBar]]:
        yield []

        yield [
            MarketBar(
                timestamp=request.start_time,
                open=2625.0,
                high=2626.0,
                low=2624.0,
                close=2625.5,
                volume=None,
                provider="stub",
                symbol=request.symbol,
                interval=request.interval,
            )
        ]


def test_pipeline_skips_empty_provider_chunks() -> None:
    request = HistoricalDataRequest(
        symbol="XAUUSD",
        interval="1min",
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
    )
    provider = EmptyChunkMarketDataProvider()
    writer = SpyHistoricalBarWriter()
    pipeline = HistoricalDownloadPipeline()

    result = pipeline.run(
        provider=provider,
        writer=writer,
        request=request,
    )

    assert len(writer.written_chunks) == 1
    assert result.chunk_count == 1
    assert result.bar_count == 1
