from src.research.observations.schema import (
    CORE_OBSERVATION_COLUMNS,
    LIQUIDITY_OBSERVATION_COLUMNS,
    METADATA_OBSERVATION_COLUMNS,
    OUTCOME_OBSERVATION_COLUMNS,
)


def test_observation_schema_defines_core_columns() -> None:
    assert CORE_OBSERVATION_COLUMNS == (
        "timestamp",
        "signal_name",
        "direction",
    )


def test_observation_schema_defines_outcome_columns() -> None:
    assert OUTCOME_OBSERVATION_COLUMNS == (
        "outcome_value",
        "horizon",
    )


def test_observation_schema_defines_metadata_columns() -> None:
    assert METADATA_OBSERVATION_COLUMNS == (
        "event_metadata",
        "outcome_metadata",
    )


def test_observation_schema_defines_liquidity_columns() -> None:
    assert LIQUIDITY_OBSERVATION_COLUMNS == (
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

from src.research.observations.schema import (
    EXPANSION_WALK_FORWARD_OBSERVATION_COLUMNS,
    SEASONALITY_OBSERVATION_COLUMNS,
    STATISTICAL_VALIDATION_OBSERVATION_COLUMNS,
    WALK_FORWARD_REGIME_COLUMNS,
)


def test_observation_schema_defines_statistical_validation_projection() -> None:
    assert STATISTICAL_VALIDATION_OBSERVATION_COLUMNS == (
        "outcome_value",
        "session",
        "weekday",
        "breakout_strength_bucket",
        "pdh_distance_bucket",
        "pdl_distance_bucket",
        *SEASONALITY_OBSERVATION_COLUMNS,
    )


def test_observation_schema_defines_walk_forward_regime_columns() -> None:
    assert WALK_FORWARD_REGIME_COLUMNS == (
        "atr_regime",
        "range_compression_regime",
        "parkinson_volatility_regime",
    )

def test_observation_schema_defines_expansion_walk_forward_projection() -> None:
    assert EXPANSION_WALK_FORWARD_OBSERVATION_COLUMNS == (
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


def test_observation_schema_defines_seasonality_columns() -> None:
    assert SEASONALITY_OBSERVATION_COLUMNS == (
        "hour_of_day",
        "hour_bucket",
        "day_of_month",
        "week_of_month",
        "month",
    )

def test_statistical_validation_projection_includes_seasonality() -> None:
    for column in SEASONALITY_OBSERVATION_COLUMNS:
        assert (
            column
            in STATISTICAL_VALIDATION_OBSERVATION_COLUMNS
        )


def test_expansion_walk_forward_projection_includes_seasonality() -> None:
    for column in SEASONALITY_OBSERVATION_COLUMNS:
        assert (
            column
            in EXPANSION_WALK_FORWARD_OBSERVATION_COLUMNS
        )


def test_walk_forward_validation_projection_uses_raw_regime_inputs() -> None:
    from src.research.observations.schema import (
        WALK_FORWARD_VALIDATION_OBSERVATION_COLUMNS,
    )

    assert "atr" in (
        WALK_FORWARD_VALIDATION_OBSERVATION_COLUMNS
    )

    assert "range_compression_ratio_20" in (
        WALK_FORWARD_VALIDATION_OBSERVATION_COLUMNS
    )

    assert "parkinson_volatility_20" in (
        WALK_FORWARD_VALIDATION_OBSERVATION_COLUMNS
    )

    for column in WALK_FORWARD_REGIME_COLUMNS:
        assert (
            column
            not in WALK_FORWARD_VALIDATION_OBSERVATION_COLUMNS
        )
