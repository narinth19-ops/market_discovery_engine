from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


class FileDownloadCheckpointStore:
    def __init__(
        self,
        path: str | Path,
    ) -> None:
        self._path = Path(path)

    def load(self) -> datetime | None:
        if not self._path.exists():
            return None

        value = self._path.read_text(
            encoding="utf-8",
        ).strip()

        return datetime.fromisoformat(value)

    def save(
        self,
        timestamp: datetime,
    ) -> None:
        self._path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        normalized = timestamp.astimezone(
            timezone.utc,
        )

        self._path.write_text(
            normalized.isoformat(),
            encoding="utf-8",
        )
