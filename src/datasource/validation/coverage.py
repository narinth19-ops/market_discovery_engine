from dataclasses import dataclass, field
from datetime import datetime

from src.datasource.validation.gap_classifier import (
    GapClassification,
)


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
    gap_classifications: list[GapClassification] = field(
        default_factory=list
    )

    @property
    def total_missing_intervals(self) -> int:
        return len(self.missing_intervals)

    @property
    def expected_market_gaps(self) -> int:
        return sum(
            classification.duration_hours
            for classification in self.gap_classifications
            if classification.expected
        )

    @property
    def unexpected_gaps(self) -> int:
        return sum(
            classification.duration_hours
            for classification in self.gap_classifications
            if not classification.expected
        )
