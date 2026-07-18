from __future__ import annotations

from src.research.signal_filters.atr_regime_signal_filter import (
    ATRRegimeSignalFilter,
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
from src.research.signal_filters.pdh_distance_signal_filter import (
    PDHDistanceSignalFilter,
)
from src.research.signal_filters.pdl_distance_signal_filter import (
    PDLDistanceSignalFilter,
)
from src.research.signal_filters.parkinson_volatility_signal_filter import (
    ParkinsonVolatilitySignalFilter,
)
from src.research.signal_filters.range_compression_regime_signal_filter import (
    RangeCompressionRegimeSignalFilter,
)
from src.research.signal_filters.previous_day_high_recovery_distance_signal_filter import (
    PreviousDayHighRecoveryDistanceSignalFilter,
)
from src.research.signal_filters.previous_day_high_rejection_signal_filter import (
    PreviousDayHighRejectionSignalFilter,
)
from src.research.signal_filters.previous_day_high_sweep_distance_signal_filter import (
    PreviousDayHighSweepDistanceSignalFilter,
)
from src.research.signal_filters.previous_day_low_recovery_distance_signal_filter import (
    PreviousDayLowRecoveryDistanceSignalFilter,
)
from src.research.signal_filters.previous_day_low_rejection_signal_filter import (
    PreviousDayLowRejectionSignalFilter,
)
from src.research.signal_filters.previous_day_low_sweep_distance_signal_filter import (
    PreviousDayLowSweepDistanceSignalFilter,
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
from src.research.signal_filters.registry import (
    SignalFilterRegistry,
)


def create_default_registry() -> SignalFilterRegistry:
    registry = SignalFilterRegistry()

    registry.register(
        "atr_regime",
        ATRRegimeSignalFilter,
    )

    registry.register(
        "range_compression_regime",
        RangeCompressionRegimeSignalFilter,
    )

    registry.register(
        "parkinson_volatility_regime",
        ParkinsonVolatilitySignalFilter,
    )

    registry.register(
        "session",
        SessionSignalFilter,
    )

    registry.register(
        "weekday",
        WeekdaySignalFilter,
    )

    registry.register(
        "breakout_strength",
        BreakoutStrengthSignalFilter,
    )

    registry.register(
        "hour_of_day",
        HourOfDaySignalFilter,
    )

    registry.register(
        "hour_bucket",
        HourBucketSignalFilter,
    )

    registry.register(
        "day_of_month",
        DayOfMonthSignalFilter,
    )

    registry.register(
        "week_of_month",
        WeekOfMonthSignalFilter,
    )

    registry.register(
        "month",
        MonthSignalFilter,
    )

    registry.register(
        "pdh_distance",
        PDHDistanceSignalFilter,
    )

    registry.register(
        "pdl_distance",
        PDLDistanceSignalFilter,
    )

    registry.register(
        "previous_day_high_recovery_distance",
        PreviousDayHighRecoveryDistanceSignalFilter,
    )

    registry.register(
        "previous_day_high_rejection",
        PreviousDayHighRejectionSignalFilter,
    )

    registry.register(
        "previous_day_high_sweep_distance",
        PreviousDayHighSweepDistanceSignalFilter,
    )

    registry.register(
        "previous_day_low_recovery_distance",
        PreviousDayLowRecoveryDistanceSignalFilter,
    )

    registry.register(
        "previous_day_low_rejection",
        PreviousDayLowRejectionSignalFilter,
    )

    registry.register(
        "previous_day_low_sweep_distance",
        PreviousDayLowSweepDistanceSignalFilter,
    )

    return registry
