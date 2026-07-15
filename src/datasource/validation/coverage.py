from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class DatasetCoverageReport:
    symbol: str
    timeframe: str
    source: str
    row_count: int
    start_time: datetime
    end_time: datetime
    coverage_ratio: float
    missing_intervals: list[datetime] = field(
        default_factory=list
    )
