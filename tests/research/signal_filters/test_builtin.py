from __future__ import annotations

from src.research.signal_filters.atr_regime_signal_filter import (
    ATRRegimeSignalFilter,
)
from src.research.signal_filters.session_signal_filter import (
    SessionSignalFilter,
)
from src.research.signal_filters.weekday_signal_filter import (
    WeekdaySignalFilter,
)
from src.research.signal_filters.week_of_month_signal_filter import (
    WeekOfMonthSignalFilter,
)
from src.research.signal_filters.breakout_strength_signal_filter import (
    BreakoutStrengthSignalFilter,
)
from src.research.signal_filters.day_of_month_signal_filter import (
    DayOfMonthSignalFilter,
)
from src.research.signal_filters.hour_of_day_signal_filter import (
    HourOfDaySignalFilter,
)
from src.research.signal_filters.hour_bucket_signal_filter import (
    HourBucketSignalFilter,
)
from src.research.signal_filters.month_signal_filter import (
    MonthSignalFilter,
)
from src.research.signal_filters.parkinson_volatility_signal_filter import (
    ParkinsonVolatilitySignalFilter,
)
from src.research.signal_filters.pdh_distance_signal_filter import (
    PDHDistanceSignalFilter,
)
from src.research.signal_filters.pdl_distance_signal_filter import (
    PDLDistanceSignalFilter,
)
from src.research.signal_filters.range_compression_regime_signal_filter import (
    RangeCompressionRegimeSignalFilter,
)
from src.research.signal_filters.builtin import (
    create_default_registry,
)


def test_default_registry_contains_all_signal_filters() -> None:
    registry = create_default_registry()

    assert registry.resolve("atr_regime") is ATRRegimeSignalFilter
    assert (
        registry.resolve("range_compression_regime")
        is RangeCompressionRegimeSignalFilter
    )
    assert (
        registry.resolve("parkinson_volatility_regime")
        is ParkinsonVolatilitySignalFilter
    )
    assert registry.resolve("session") is SessionSignalFilter
    assert registry.resolve("weekday") is WeekdaySignalFilter
    assert (
        registry.resolve("breakout_strength")
        is BreakoutStrengthSignalFilter
    )
    assert (
        registry.resolve("pdh_distance")
        is PDHDistanceSignalFilter
    )
    assert (
        registry.resolve("pdl_distance")
        is PDLDistanceSignalFilter
    )

    assert (
        registry.resolve("hour_of_day")
        is HourOfDaySignalFilter
    )

    assert (
        registry.resolve("hour_bucket")
        is HourBucketSignalFilter
    )

    assert (
        registry.resolve("day_of_month")
        is DayOfMonthSignalFilter
    )

    assert (
        registry.resolve("week_of_month")
        is WeekOfMonthSignalFilter
    )

    assert (
        registry.resolve("month")
        is MonthSignalFilter
    )
