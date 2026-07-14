from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class HistoricalDataRequest:
    symbol: str
    interval: str
    start_time: datetime
    end_time: datetime
    chunk_size: int
