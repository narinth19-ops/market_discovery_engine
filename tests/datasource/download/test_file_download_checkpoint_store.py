from datetime import datetime, timezone
from pathlib import Path

from src.datasource.download.checkpoint import (
    FileDownloadCheckpointStore,
)


def test_checkpoint_store_returns_none_when_file_does_not_exist(
    tmp_path: Path,
) -> None:
    store = FileDownloadCheckpointStore(
        tmp_path / "download.checkpoint"
    )

    assert store.load() is None


def test_checkpoint_store_saves_and_loads_utc_timestamp(
    tmp_path: Path,
) -> None:
    checkpoint_path = (
        tmp_path / "nested" / "download.checkpoint"
    )

    store = FileDownloadCheckpointStore(
        checkpoint_path
    )

    timestamp = datetime(
        2026,
        3,
        15,
        12,
        30,
        tzinfo=timezone.utc,
    )

    store.save(timestamp)

    assert checkpoint_path.exists()
    assert store.load() == timestamp
