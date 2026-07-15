from __future__ import annotations

from datetime import timedelta
from typing import Protocol

from src.datasource.download.pipeline import (
    HistoricalDownloadPipeline,
)
from src.datasource.download.result import (
    HistoricalDownloadResult,
)
from src.datasource.providers.base import (
    MarketDataProvider,
)
from src.datasource.providers.historical_request import (
    HistoricalDataRequest,
)
from src.datasource.writers.base import (
    HistoricalBarWriter,
)


class DownloadCheckpointStore(Protocol):
    def load(self):
        ...

    def save(self, timestamp) -> None:
        ...


class ResumableHistoricalDownload:
    def __init__(
        self,
        *,
        pipeline: HistoricalDownloadPipeline,
        checkpoint_store: DownloadCheckpointStore,
        window_size: timedelta,
    ) -> None:
        self._pipeline = pipeline
        self._checkpoint_store = checkpoint_store
        self._window_size = window_size

    def run(
        self,
        *,
        provider: MarketDataProvider,
        writer: HistoricalBarWriter,
        request: HistoricalDataRequest,
    ) -> HistoricalDownloadResult:
        checkpoint = self._checkpoint_store.load()

        window_start = request.start_time

        if (
            checkpoint is not None
            and checkpoint > window_start
        ):
            window_start = checkpoint

        total_chunk_count = 0
        total_bar_count = 0
        last_timestamp = None

        while window_start < request.end_time:
            window_end = min(
                window_start + self._window_size,
                request.end_time,
            )

            window_request = HistoricalDataRequest(
                symbol=request.symbol,
                interval=request.interval,
                start_time=window_start,
                end_time=window_end,
                chunk_size=request.chunk_size,
            )

            result = self._pipeline.run(
                provider=provider,
                writer=writer,
                request=window_request,
            )

            total_chunk_count += result.chunk_count
            total_bar_count += result.bar_count

            if result.last_timestamp is not None:
                last_timestamp = result.last_timestamp

            if result.last_timestamp is not None:
                self._checkpoint_store.save(
                    result.last_timestamp
                )

            window_start = window_end

        return HistoricalDownloadResult(
            chunk_count=total_chunk_count,
            bar_count=total_bar_count,
            last_timestamp=last_timestamp,
        )
