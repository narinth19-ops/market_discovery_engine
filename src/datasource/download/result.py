from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class HistoricalDownloadResult:
    chunk_count: int
    bar_count: int
    last_timestamp: datetime | None = None
