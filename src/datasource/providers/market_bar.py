from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class MarketBar:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float | None
    provider: str
    symbol: str
    interval: str
