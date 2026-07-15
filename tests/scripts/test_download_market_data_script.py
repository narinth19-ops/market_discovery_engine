from datetime import datetime, timezone

import scripts.download_market_data as runner

from src.datasource.download.result import HistoricalDownloadResult
from src.datasource.providers.historical_request import (
    HistoricalDataRequest,
)


class SpyHistoricalDownloadPipeline:
    def __init__(self) -> None:
        self.provider = None
        self.writer = None
        self.request = None

    def run(
        self,
        provider,
        writer,
        request,
    ) -> HistoricalDownloadResult:
        self.provider = provider
        self.writer = writer
        self.request = request

        return HistoricalDownloadResult(
            chunk_count=2,
            bar_count=150,
        )


def test_run_delegates_to_historical_download_pipeline():
    provider = object()
    writer = object()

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
            1,
            2,
            tzinfo=timezone.utc,
        ),
        chunk_size=5000,
    )

    pipeline = SpyHistoricalDownloadPipeline()

    result = runner.run(
        provider=provider,
        writer=writer,
        request=request,
        pipeline=pipeline,
    )

    assert pipeline.provider is provider
    assert pipeline.writer is writer
    assert pipeline.request is request

    assert result == HistoricalDownloadResult(
        chunk_count=2,
        bar_count=150,
    )
