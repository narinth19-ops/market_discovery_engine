from __future__ import annotations

from src.features.base import Feature
from src.features.returns_feature import ReturnsFeature
from src.features.true_range_feature import TrueRangeFeature
from src.features.atr_feature import ATRFeature
from src.features.breakout_strength import BreakoutStrengthFeature
from src.features.breakout_strength_bucket import BreakoutStrengthBucketFeature
from src.features.previous_day_levels import PreviousDayLevelsFeature
from src.features.parkinson_volatility import (
    ParkinsonVolatilityFeature,
)
from src.features.previous_day_high_recovery_distance_bucket import (
    PreviousDayHighRecoveryDistanceBucketFeature,
)
from src.features.previous_day_high_sweep_distance_bucket import (
    PreviousDayHighSweepDistanceBucketFeature,
)
from src.features.previous_day_low_recovery_distance_bucket import (
    PreviousDayLowRecoveryDistanceBucketFeature,
)
from src.features.previous_day_low_sweep_distance_bucket import (
    PreviousDayLowSweepDistanceBucketFeature,
)
from src.features.range_compression_ratio import (
    RangeCompressionRatioFeature,
)


FEATURE_REGISTRY: dict[str, type[Feature]] = {
    "returns": ReturnsFeature,
    "true_range": TrueRangeFeature,
    "atr": ATRFeature,
    "breakout_strength": BreakoutStrengthFeature,
    "breakout_strength_bucket": BreakoutStrengthBucketFeature,
    "previous_day_levels": PreviousDayLevelsFeature,
    "parkinson_volatility": ParkinsonVolatilityFeature,
    "previous_day_high_recovery_distance_bucket": (
        PreviousDayHighRecoveryDistanceBucketFeature
    ),
    "previous_day_high_sweep_distance_bucket": (
        PreviousDayHighSweepDistanceBucketFeature
    ),
    "previous_day_low_recovery_distance_bucket": (
        PreviousDayLowRecoveryDistanceBucketFeature
    ),
    "previous_day_low_sweep_distance_bucket": (
        PreviousDayLowSweepDistanceBucketFeature
    ),
    "range_compression_ratio": RangeCompressionRatioFeature,
}


def list_features() -> list[str]:
    return sorted(FEATURE_REGISTRY.keys())


def create_feature(name: str) -> Feature:
    if name not in FEATURE_REGISTRY:
        raise ValueError(f"Unknown feature: {name}")

    return FEATURE_REGISTRY[name]()
