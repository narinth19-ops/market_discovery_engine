from datetime import datetime, timedelta, timezone

from src.datasource.download.resumable import (
    ResumableHistoricalDownload,
)
from src.datasource.download.result import HistoricalDownloadResult
from src.datasource.providers.historical_request import (
    HistoricalDataRequest,
)


class StubCheckpointStore:
    def __init__(
        self,
        checkpoint: datetime | None,
    ) -> None:
        self.checkpoint = checkpoint
        self.saved: list[datetime] = []

    def load(self) -> datetime | None:
        return self.checkpoint

    def save(
        self,
        timestamp: datetime,
    ) -> None:
        self.saved.append(timestamp)


class RecordingPipeline:
    def __init__(self) -> None:
        self.requests: list[HistoricalDataRequest] = []

    def run(
        self,
        provider,
        writer,
        request: HistoricalDataRequest,
    ) -> HistoricalDownloadResult:
        self.requests.append(request)

        return HistoricalDownloadResult(
            chunk_count=1,
            bar_count=100,
            last_timestamp=datetime(
                2026,
                1,
                3,
                tzinfo=timezone.utc,
            ),
        )


def test_resumable_download_starts_from_checkpoint_and_saves_last_timestamp():
    checkpoint = datetime(
        2026,
        1,
        2,
        tzinfo=timezone.utc,
    )

    checkpoint_store = StubCheckpointStore(
        checkpoint
    )
    pipeline = RecordingPipeline()

    downloader = ResumableHistoricalDownload(
        pipeline=pipeline,
        checkpoint_store=checkpoint_store,
        window_size=timedelta(days=1),
    )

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
            3,
            tzinfo=timezone.utc,
        ),
        chunk_size=5000,
    )

    result = downloader.run(
        provider=object(),
        writer=object(),
        request=request,
    )

    assert [
        (
            item.start_time,
            item.end_time,
        )
        for item in pipeline.requests
    ] == [
        (
            datetime(
                2026,
                1,
                2,
                tzinfo=timezone.utc,
            ),
            datetime(
                2026,
                1,
                3,
                tzinfo=timezone.utc,
            ),
        )
    ]

    assert checkpoint_store.saved == [
        datetime(
            2026,
            1,
            3,
            tzinfo=timezone.utc,
        )
    ]

    assert result == HistoricalDownloadResult(
        chunk_count=1,
        bar_count=100,
        last_timestamp=datetime(
            2026,
            1,
            3,
            tzinfo=timezone.utc,
        ),
    )
