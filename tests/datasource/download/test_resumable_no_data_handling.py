from datetime import (
    datetime,
    timezone,
    timedelta,
)

import pytest

from src.datasource.download.resumable import (
    ResumableHistoricalDownload,
)

from src.datasource.download.pipeline import (
    HistoricalDownloadPipeline,
)

from src.datasource.providers.historical_request import (
    HistoricalDataRequest,
)


class EmptyProvider:

    def iter_bars(self, request):
        raise RuntimeError(
            "No data is available"
        )
        yield


class Checkpoint:

    def load(self):
        return None

    def save(self, timestamp):
        raise AssertionError(
            "checkpoint must not advance"
        )


def test_no_data_does_not_advance_checkpoint():

    downloader = ResumableHistoricalDownload(
        pipeline=HistoricalDownloadPipeline(),
        checkpoint_store=Checkpoint(),
        window_size=timedelta(days=30),
    )

    with pytest.raises(RuntimeError):
        downloader.run(
            provider=EmptyProvider(),
            writer=object(),
            request=HistoricalDataRequest(
                symbol="XAUUSD",
                interval="1h",
                start_time=datetime(
                    2026,
                    8,
                    1,
                    tzinfo=timezone.utc,
                ),
                end_time=datetime(
                    2026,
                    9,
                    1,
                    tzinfo=timezone.utc,
                ),
                chunk_size=5000,
            ),
        )
