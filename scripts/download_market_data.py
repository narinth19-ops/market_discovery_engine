from __future__ import annotations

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


def run(
    *,
    provider: MarketDataProvider,
    writer: HistoricalBarWriter,
    request: HistoricalDataRequest,
    pipeline: HistoricalDownloadPipeline | None = None,
) -> HistoricalDownloadResult:
    active_pipeline = (
        pipeline
        if pipeline is not None
        else HistoricalDownloadPipeline()
    )

    return active_pipeline.run(
        provider=provider,
        writer=writer,
        request=request,
    )
