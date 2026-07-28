from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.features.quantile_boundary_estimator import (
    QuantileBoundaryEstimator,
)
from src.research.walk_forward.frozen_boundaries import (
    FrozenParentYearBoundaries,
)
from src.research.walk_forward.incremental import (
    IncrementalWalkForward,
)


PARENT = "session=London"
YEAR = 2021


def _write_boundaries(
    path: Path,
    **overrides: object,
) -> None:
    row = {
        "parent_candidate": PARENT,
        "test_year": YEAR,
        "q1_atr": 1.0,
        "q2_atr": 2.0,
        "q1_range_compression": 10.0,
        "q2_range_compression": 20.0,
        "q1_parkinson_volatility": 0.1,
        "q2_parkinson_volatility": 0.2,
    }
    row.update(overrides)
    pd.DataFrame([row]).to_csv(path, index=False)


def _observations() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "atr": [0.5, 1.0, 1.5, 2.0, 2.5],
            "range_compression_ratio_20": [
                5.0,
                10.0,
                15.0,
                20.0,
                25.0,
            ],
            "parkinson_volatility_20": [
                0.05,
                0.1,
                0.15,
                0.2,
                0.25,
            ],
        }
    )


def test_applies_persisted_parent_year_boundaries_with_right_closed_semantics(
    tmp_path: Path,
) -> None:
    artifact = tmp_path / "parent-evidence.csv"
    _write_boundaries(artifact)

    result = FrozenParentYearBoundaries(artifact).apply(
        parent_candidate=PARENT,
        test_year=YEAR,
        observations=_observations(),
    )

    assert result["atr_regime"].tolist() == [
        "low_atr",
        "low_atr",
        "mid_atr",
        "mid_atr",
        "high_atr",
    ]
    assert result["range_compression_regime"].tolist() == [
        "compressed",
        "compressed",
        "normal",
        "normal",
        "expanded",
    ]
    assert result["parkinson_volatility_regime"].tolist() == [
        "low",
        "low",
        "normal",
        "normal",
        "high",
    ]


def test_missing_parent_year_boundaries_fail_closed(
    tmp_path: Path,
) -> None:
    artifact = tmp_path / "parent-evidence.csv"
    _write_boundaries(artifact)
    boundaries = FrozenParentYearBoundaries(artifact)

    with pytest.raises(
        KeyError,
        match="frozen boundaries are missing",
    ):
        boundaries.apply(
            parent_candidate=PARENT,
            test_year=2022,
            observations=_observations(),
        )


def test_incomplete_persisted_boundaries_fail_closed(
    tmp_path: Path,
) -> None:
    artifact = tmp_path / "parent-evidence.csv"
    _write_boundaries(
        artifact,
        q2_parkinson_volatility=float("nan"),
    )

    with pytest.raises(
        ValueError,
        match="non-finite frozen boundaries",
    ):
        FrozenParentYearBoundaries(artifact)


def test_application_is_deterministic_and_does_not_recompute_quantiles(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    artifact = tmp_path / "parent-evidence.csv"
    _write_boundaries(artifact)
    observations = _observations()
    original = observations.copy(deep=True)
    boundaries = FrozenParentYearBoundaries(artifact)

    def fail_if_called(*args: object, **kwargs: object) -> None:
        raise AssertionError("quantiles must not be recomputed")

    monkeypatch.setattr(
        QuantileBoundaryEstimator,
        "fit",
        fail_if_called,
    )

    first = boundaries.apply(
        parent_candidate=PARENT,
        test_year=YEAR,
        observations=observations,
    )
    second = boundaries.apply(
        parent_candidate=PARENT,
        test_year=YEAR,
        observations=observations,
    )

    pd.testing.assert_frame_equal(first, second)
    pd.testing.assert_frame_equal(observations, original)


def test_reproduces_incremental_parent_evidence_bucket_assignments(
    tmp_path: Path,
) -> None:
    train = pd.DataFrame(
        {
            "atr": [0.0, 1.0, 2.0, 3.0],
            "range_compression_ratio_20": [
                0.0,
                10.0,
                20.0,
                30.0,
            ],
            "parkinson_volatility_20": [
                0.0,
                0.1,
                0.2,
                0.3,
            ],
            "session": ["asia"] * 4,
            "weekday": ["Monday"] * 4,
            "outcome_value": [0.0] * 4,
        }
    )
    test = pd.DataFrame(
        {
            "atr": [1.0, 2.0, 3.0],
            "range_compression_ratio_20": [
                10.0,
                20.0,
                30.0,
            ],
            "parkinson_volatility_20": [
                0.1,
                0.2,
                0.3,
            ],
            "session": ["london"] * 3,
            "weekday": ["Tuesday"] * 3,
            "outcome_value": [0.0] * 3,
        }
    )
    engine = IncrementalWalkForward()
    engine.transform_and_update_year(2020, train)
    expected = engine.transform_year(YEAR, test)
    metadata = engine._last_transform_metadata
    artifact = tmp_path / "parent-evidence.csv"
    _write_boundaries(artifact, **metadata)

    actual = FrozenParentYearBoundaries(artifact).apply(
        parent_candidate=PARENT,
        test_year=YEAR,
        observations=test,
    )

    for column in (
        "atr_regime",
        "range_compression_regime",
        "parkinson_volatility_regime",
    ):
        assert actual[column].tolist() == expected[column].tolist()
