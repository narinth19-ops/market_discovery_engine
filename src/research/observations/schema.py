from __future__ import annotations


CORE_OBSERVATION_COLUMNS = (
    "timestamp",
    "signal_name",
    "direction",
)

OUTCOME_OBSERVATION_COLUMNS = (
    "outcome_value",
    "horizon",
)

METADATA_OBSERVATION_COLUMNS = (
    "event_metadata",
    "outcome_metadata",
)

LIQUIDITY_OBSERVATION_COLUMNS = (
    "previous_day_high_rejection",
    "previous_day_low_rejection",
    "previous_day_high_sweep_distance",
    "previous_day_low_sweep_distance",
    "previous_day_high_recovery_distance",
    "previous_day_low_recovery_distance",
    "previous_day_high_sweep_distance_bucket",
    "previous_day_low_sweep_distance_bucket",
    "previous_day_high_recovery_distance_bucket",
    "previous_day_low_recovery_distance_bucket",
)


SEASONALITY_OBSERVATION_COLUMNS = (
    "hour_of_day",
    "hour_bucket",
    "day_of_month",
    "week_of_month",
    "month",
)

WALK_FORWARD_REGIME_COLUMNS = (
    "atr_regime",
    "range_compression_regime",
    "parkinson_volatility_regime",
)


WALK_FORWARD_VALIDATION_OBSERVATION_COLUMNS = (
    "timestamp",
    "outcome_value",
    "outcome_metadata",
    "atr",
    "range_compression_ratio_20",
    "parkinson_volatility_20",
    "session",
    "weekday",
    "breakout_strength_bucket",
    "pdh_distance_bucket",
    "pdl_distance_bucket",
    *WALK_FORWARD_REGIME_COLUMNS,
    *SEASONALITY_OBSERVATION_COLUMNS,
)


STATISTICAL_VALIDATION_OBSERVATION_COLUMNS = (
    "outcome_value",
    "session",
    "weekday",
    "breakout_strength_bucket",
    "pdh_distance_bucket",
    "pdl_distance_bucket",
    *SEASONALITY_OBSERVATION_COLUMNS,
)


EXPANSION_WALK_FORWARD_OBSERVATION_COLUMNS = (
    "timestamp",
    "outcome_value",
    "atr",
    "parkinson_volatility_20",
    "session",
    "weekday",
    "atr_regime",
    "range_compression_regime",
    "parkinson_volatility_regime",
    "breakout_strength_bucket",
    "pdh_distance_bucket",
    "pdl_distance_bucket",
    *SEASONALITY_OBSERVATION_COLUMNS,
)
