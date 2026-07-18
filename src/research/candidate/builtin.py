from __future__ import annotations

from src.research.candidate.atr_regime_dimension_provider import (
    ATRRegimeDimensionProvider,
)
from src.research.candidate.breakout_strength_dimension_provider import (
    BreakoutStrengthDimensionProvider,
)
from src.research.candidate.parkinson_volatility_regime_dimension_provider import (
    ParkinsonVolatilityRegimeDimensionProvider,
)
from src.research.candidate.pdh_distance_dimension_provider import (
    PDHDistanceDimensionProvider,
)
from src.research.candidate.pdl_distance_dimension_provider import (
    PDLDistanceDimensionProvider,
)
from src.research.candidate.range_compression_regime_dimension_provider import (
    RangeCompressionRegimeDimensionProvider,
)
from src.research.candidate.previous_day_high_recovery_dimension_provider import (
    PreviousDayHighRecoveryDimensionProvider,
)
from src.research.candidate.previous_day_high_rejection_dimension_provider import (
    PreviousDayHighRejectionDimensionProvider,
)
from src.research.candidate.previous_day_low_rejection_dimension_provider import (
    PreviousDayLowRejectionDimensionProvider,
)
from src.research.candidate.previous_day_low_recovery_dimension_provider import (
    PreviousDayLowRecoveryDimensionProvider,
)
from src.research.candidate.previous_day_high_sweep_distance_bucket_dimension_provider import (
    PreviousDayHighSweepDistanceBucketDimensionProvider,
)
from src.research.candidate.previous_day_low_sweep_distance_bucket_dimension_provider import (
    PreviousDayLowSweepDistanceBucketDimensionProvider,
)
from src.research.candidate.provider_registry import (
    CandidateDimensionProviderRegistry,
)
from src.research.candidate.session_dimension_provider import (
    SessionDimensionProvider,
)
from src.research.candidate.weekday_dimension_provider import (
    WeekdayDimensionProvider,
)
from src.research.candidate.seasonality_dimension_provider import (
    SeasonalityDimensionProvider,
)


def create_default_provider_registry(
) -> CandidateDimensionProviderRegistry:
    registry = CandidateDimensionProviderRegistry()

    registry.register(
        BreakoutStrengthDimensionProvider()
    )
    registry.register(
        ATRRegimeDimensionProvider()
    )
    registry.register(
        RangeCompressionRegimeDimensionProvider()
    )
    registry.register(
        ParkinsonVolatilityRegimeDimensionProvider()
    )
    registry.register(
        SessionDimensionProvider()
    )
    registry.register(
        WeekdayDimensionProvider()
    )
    registry.register(
        PDHDistanceDimensionProvider()
    )
    registry.register(
        PDLDistanceDimensionProvider()
    )
    registry.register(
        PreviousDayHighRecoveryDimensionProvider()
    )
    registry.register(
        PreviousDayHighRejectionDimensionProvider()
    )
    registry.register(
        PreviousDayLowRejectionDimensionProvider()
    )
    registry.register(
        PreviousDayLowRecoveryDimensionProvider()
    )
    registry.register(
        PreviousDayHighSweepDistanceBucketDimensionProvider()
    )
    registry.register(
        PreviousDayLowSweepDistanceBucketDimensionProvider()
    )
    registry.register(
        SeasonalityDimensionProvider()
    )

    return registry
