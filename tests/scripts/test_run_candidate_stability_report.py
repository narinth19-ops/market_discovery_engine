from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from scripts.run_candidate_stability_report import (
    normalize_walk_forward_schema,
    run,
)


def test_normalize_walk_forward_schema_maps_production_columns() -> None:
    source = pd.DataFrame(
        {
            "candidate": [
                "session=London__atr_regime=high",
            ],
            "test_year": [2021],
            "mean_r": [0.25],
            "count": [120],
            "train_start_year": [2015],
            "train_end_year": [2020],
            "median_r": [1.0],
            "win_rate": [0.60],
            "profit_factor": [1.50],
            "q1_atr": [0.40],
            "q2_atr": [0.80],
        }
    )

    result = normalize_walk_forward_schema(source)

    expected = pd.DataFrame(
        {
            "candidate": [
                "session=London__atr_regime=high",
            ],
            "fold": ["2015-2020->2021"],
            "mean_outcome": [0.25],
            "sample_count": [120],
        }
    )

    pd.testing.assert_frame_equal(
        result,
        expected,
    )


def test_normalize_walk_forward_schema_does_not_mutate_input() -> None:
    source = pd.DataFrame(
        {
            "candidate": ["session=London"],
            "train_start_year": [2015],
            "train_end_year": [2020],
            "test_year": [2021],
            "mean_r": [0.25],
            "count": [100],
        }
    )

    original = source.copy(deep=True)

    normalize_walk_forward_schema(source)

    pd.testing.assert_frame_equal(
        source,
        original,
    )


@pytest.mark.parametrize(
    "missing_column",
    [
        "candidate",
        "train_start_year",
        "train_end_year",
        "test_year",
        "mean_r",
        "count",
    ],
)
def test_normalize_walk_forward_schema_rejects_missing_columns(
    missing_column: str,
) -> None:
    source = pd.DataFrame(
        {
            "candidate": ["session=London"],
            "train_start_year": [2015],
            "train_end_year": [2020],
            "test_year": [2021],
            "mean_r": [0.25],
            "count": [100],
        }
    ).drop(
        columns=[missing_column]
    )

    with pytest.raises(
        ValueError,
        match="Missing required walk-forward columns",
    ):
        normalize_walk_forward_schema(source)


def test_run_generates_candidate_stability_report(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "candidate_discovery_walk_forward.csv"
    )
    output_path = (
        tmp_path
        / "candidate_stability.csv"
    )

    source = pd.DataFrame(
        {
            "candidate": [
                "session=London__atr_regime=high",
                "session=London__atr_regime=high",
                "session=NewYork__atr_regime=mid",
                "session=NewYork__atr_regime=mid",
            ],
            "test_year": [
                2021,
                2022,
                2021,
                2022,
            ],
            "mean_r": [
                0.10,
                0.20,
                0.15,
                -0.10,
            ],
            "count": [
                120,
                130,
                110,
                115,
            ],
            "train_start_year": [
                2015,
                2015,
                2015,
                2015,
            ],
            "train_end_year": [
                2020,
                2021,
                2020,
                2021,
            ],
            "median_r": [
                1.0,
                1.0,
                1.0,
                -1.0,
            ],
            "win_rate": [
                0.60,
                0.65,
                0.55,
                0.45,
            ],
            "profit_factor": [
                1.50,
                1.75,
                1.20,
                0.80,
            ],
            "q1_atr": [
                0.40,
                0.42,
                0.40,
                0.42,
            ],
            "q2_atr": [
                0.80,
                0.82,
                0.80,
                0.82,
            ],
        }
    )

    source.to_csv(
        input_path,
        index=False,
    )

    result = run(
        input_path=input_path,
        output_path=output_path,
        minimum_reliable_sample_count=100,
    )

    assert output_path.exists()
    assert len(result) == 2

    written = pd.read_csv(
        output_path
    )

    pd.testing.assert_frame_equal(
        written,
        result,
        check_dtype=False,
    )

    london = result.loc[
        result["candidate"]
        == "session=London__atr_regime=high"
    ].iloc[0]

    assert london["fold_count"] == 2
    assert london["positive_fold_count"] == 2
    assert london["positive_fold_ratio"] == pytest.approx(1.0)
    assert london["mean_outcome"] == pytest.approx(0.15)
    assert london["stability_score"] == pytest.approx(1.0)


def test_normalize_walk_forward_schema_drops_invalid_fold_rows() -> None:
    source = pd.DataFrame(
        {
            "candidate": [
                "session=London",
                "session=London",
                "session=London",
                "session=London",
            ],
            "train_start_year": [
                2015,
                2015,
                2015,
                2015,
            ],
            "train_end_year": [
                2020,
                2021,
                2022,
                2023,
            ],
            "test_year": [
                2021,
                2022,
                2023,
                2024,
            ],
            "mean_r": [
                0.10,
                float("nan"),
                0.20,
                0.30,
            ],
            "count": [
                100,
                100,
                0,
                120,
            ],
        }
    )

    result = normalize_walk_forward_schema(source)

    expected = pd.DataFrame(
        {
            "candidate": [
                "session=London",
                "session=London",
            ],
            "fold": [
                "2015-2020->2021",
                "2015-2023->2024",
            ],
            "mean_outcome": [
                0.10,
                0.30,
            ],
            "sample_count": [
                100,
                120,
            ],
        }
    )

    pd.testing.assert_frame_equal(
        result.reset_index(drop=True),
        expected,
        check_dtype=False,
    )
