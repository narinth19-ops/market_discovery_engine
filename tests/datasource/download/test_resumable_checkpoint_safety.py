from datetime import (
    datetime,
    timezone,
    timedelta,
)

from src.datasource.download.resumable import (
    ResumableHistoricalDownload,
)

from src.datasource.download.pipeline import (
    HistoricalDownloadPipeline,
)

from src.datasource.providers.historical_request import (
    HistoricalDataRequest,
)

from src.datasource.providers.market_bar import (
    MarketBar,
)


class SpyCheckpointStore:

    def __init__(self):
        self.saved = None

    def load(self):
        return None

    def save(self, timestamp):
        self.saved = timestamp


class PartialProvider:

    def iter_bars(self, request):
        yield [
            MarketBar(
                timestamp=datetime(
                    2026,
                    7,
                    15,
                    2,
                    tzinfo=timezone.utc,
                ),
                open=4300,
                high=4310,
                low=4290,
                close=4305,
                volume=None,
                provider="test",
                symbol="XAUUSD",
                interval="1h",
            )
        ]


class SpyWriter:

    def write_bars(self, bars):
        pass


def test_checkpoint_uses_last_received_bar_timestamp():

    checkpoint = SpyCheckpointStore()

    downloader = ResumableHistoricalDownload(
        pipeline=HistoricalDownloadPipeline(),
        checkpoint_store=checkpoint,
        window_size=timedelta(days=30),
    )

    downloader.run(
        provider=PartialProvider(),
        writer=SpyWriter(),
        request=HistoricalDataRequest(
            symbol="XAUUSD",
            interval="1h",
            start_time=datetime(
                2026,
                7,
                1,
                tzinfo=timezone.utc,
            ),
            end_time=datetime(
                2026,
                8,
                1,
                tzinfo=timezone.utc,
            ),
            chunk_size=5000,
        ),
    )

    assert checkpoint.saved == datetime(
        2026,
        7,
        15,
        2,
        tzinfo=timezone.utc,
    )
