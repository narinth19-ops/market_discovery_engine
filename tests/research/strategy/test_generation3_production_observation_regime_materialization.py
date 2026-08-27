from datetime import datetime
import hashlib
from pathlib import Path

import pandas as pd


RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)
RESULT_SHA256 = (
    "d9724b6159fbf44870e944390f8e36644e46044bf02ef2037cb697a2c8068fc0"
)


def _materialize(calibration_rows, runtime_rows):
    from src.research.strategy.generation3_production_observation_regime_materialization import (
        materialize_generation3_production_observation_regimes,
    )

    return materialize_generation3_production_observation_regimes(
        calibration_rows=calibration_rows,
        runtime_rows=runtime_rows,
    )


def _row(year, value, *, session="Asia"):
    return {
        "timestamp": datetime(year, 1, 1),
        "atr": 1.0,
        "session": session,
        "unchanged": "sentinel",
        "range_compression_ratio_20": value,
        "parkinson_volatility_20": value,
    }


def test_2015_is_calibration_only_and_2016_uses_2015_boundaries() -> None:
    calibration = [_row(2015, value) for value in (0.0, 3.0, 6.0)]
    runtime = [_row(2016, value) for value in (1.0, 3.0, 5.0)]

    transformed = _materialize(calibration, runtime)

    assert [row["timestamp"].year for row in transformed] == [2016] * 3
    assert [row["range_compression_regime"] for row in transformed] == [
        "compressed",
        "normal",
        "expanded",
    ]
    assert [row["parkinson_volatility_regime"] for row in transformed] == [
        "low",
        "normal",
        "high",
    ]


def test_2016_values_do_not_affect_their_own_assignments() -> None:
    calibration = [_row(2015, value) for value in (0.0, 3.0, 6.0)]
    target = _row(2016, 5.0)

    alone = _materialize(calibration, [target])[0]
    with_extremes = _materialize(
        calibration,
        [target, _row(2016, -1_000.0), _row(2016, 1_000.0)],
    )[0]

    assert alone["range_compression_regime"] == "expanded"
    assert with_extremes["range_compression_regime"] == "expanded"
    assert alone["parkinson_volatility_regime"] == "high"
    assert with_extremes["parkinson_volatility_regime"] == "high"


def test_2017_boundaries_include_2015_and_2016_prior_state() -> None:
    calibration = [_row(2015, value) for value in (0.0, 3.0, 6.0)]
    runtime = [
        *[_row(2016, value) for value in (9.0, 12.0, 15.0)],
        _row(2017, 7.0),
    ]

    transformed = _materialize(calibration, runtime)

    assert transformed[-1]["range_compression_regime"] == "normal"
    assert transformed[-1]["parkinson_volatility_regime"] == "normal"


def test_session_and_unrelated_columns_are_unchanged() -> None:
    transformed = _materialize(
        [_row(2015, value) for value in (0.0, 3.0, 6.0)],
        [_row(2016, 3.0, session="Asia")],
    )[0]

    assert transformed["session"] == "Asia"
    assert transformed["unchanged"] == "sentinel"


def test_nan_behavior_matches_walk_forward_quantile_state() -> None:
    from src.research.walk_forward.quantile_state import WalkForwardQuantileState

    calibration_values = pd.Series([0.0, 3.0, 6.0])
    state = WalkForwardQuantileState(
        source_column="range_compression_ratio_20",
        output_column="range_compression_regime",
        quantiles=(1 / 3, 2 / 3),
        labels=("compressed", "normal", "expanded"),
    )
    state.fit(calibration_values)
    expected = state.transform(
        pd.DataFrame({"range_compression_ratio_20": [float("nan")]})
    )["range_compression_regime"].iloc[0]

    observed = _materialize(
        [_row(2015, value) for value in calibration_values],
        [_row(2016, float("nan"))],
    )[0]["range_compression_regime"]

    assert pd.isna(observed)
    assert pd.isna(expected)


def test_existing_result_is_never_published_or_modified() -> None:
    before = hashlib.sha256(RESULT.read_bytes()).hexdigest()
    _materialize(
        [_row(2015, value) for value in (0.0, 3.0, 6.0)],
        [_row(2016, 3.0)],
    )
    after = hashlib.sha256(RESULT.read_bytes()).hexdigest()

    assert before == RESULT_SHA256
    assert after == RESULT_SHA256
