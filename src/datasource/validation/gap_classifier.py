from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum


class GapCategory(str, Enum):
    WEEKEND = "weekend"
    MARKET_CLOSE = "market_close"
    UNEXPECTED = "unexpected"


@dataclass(frozen=True)
class GapClassification:
    start: datetime
    end: datetime
    category: GapCategory
    expected: bool

    @property
    def duration_hours(self) -> int:
        return int((self.end - self.start) / timedelta(hours=1)) + 1


class GapClassifier:
    def classify(
        self,
        *,
        start: datetime,
        end: datetime,
    ) -> GapClassification:
        if end < start:
            raise ValueError(
                "gap end must not be earlier than gap start"
            )

        if start.date() != end.date() and self._is_weekend_interval(
            start=start,
            end=end,
        ):
            return GapClassification(
                start=start,
                end=end,
                category=GapCategory.WEEKEND,
                expected=True,
            )

        if start.weekday() >= 5 and end.weekday() >= 5:
            return GapClassification(
                start=start,
                end=end,
                category=GapCategory.MARKET_CLOSE,
                expected=True,
            )

        return GapClassification(
            start=start,
            end=end,
            category=GapCategory.UNEXPECTED,
            expected=False,
        )

    @staticmethod
    def _is_weekend_interval(
        *,
        start: datetime,
        end: datetime,
    ) -> bool:
        current = start

        while current <= end:
            if current.weekday() < 5:
                return False

            current += timedelta(hours=1)

        return True
