from dataclasses import dataclass


@dataclass(frozen=True)
class HistoricalDownloadResult:
    chunk_count: int
    bar_count: int
