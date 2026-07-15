from src.datasource.download.result import (
    HistoricalDownloadResult,
)
from src.datasource.providers.base import MarketDataProvider
from src.datasource.providers.historical_request import (
    HistoricalDataRequest,
)
from src.datasource.writers.base import HistoricalBarWriter


class HistoricalDownloadPipeline:
    def run(
        self,
        provider: MarketDataProvider,
        writer: HistoricalBarWriter,
        request: HistoricalDataRequest,
    ) -> HistoricalDownloadResult:
        chunk_count = 0
        bar_count = 0

        for bars in provider.iter_bars(request):
            if not bars:
                continue

            writer.write_bars(bars)
            chunk_count += 1
            bar_count += len(bars)

        return HistoricalDownloadResult(
            chunk_count=chunk_count,
            bar_count=bar_count,
        )
