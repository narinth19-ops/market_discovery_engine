from __future__ import annotations

import pandas as pd

from src.research.observations.repository import (
    ObservationCacheRepository,
)


def test_observation_cache_repository_loads_all_cache_files(
    tmp_path,
) -> None:
    df_2020 = pd.DataFrame(
        [
            {
                "timestamp": pd.Timestamp("2020-01-01"),
                "outcome_value": 1.0,
            }
        ]
    )
    df_2021 = pd.DataFrame(
        [
            {
                "timestamp": pd.Timestamp("2021-01-01"),
                "outcome_value": -1.0,
            }
        ]
    )

    df_2020.to_parquet(
        tmp_path / "observations_2020.parquet",
        index=False,
    )
    df_2021.to_parquet(
        tmp_path / "observations_2021.parquet",
        index=False,
    )

    repository = ObservationCacheRepository(
        tmp_path
    )

    result = repository.load_all()

    assert sorted(result.keys()) == [
        2020,
        2021,
    ]

    pd.testing.assert_frame_equal(
        result[2020],
        df_2020,
    )
    pd.testing.assert_frame_equal(
        result[2021],
        df_2021,
    )


def test_observation_cache_repository_iterates_cache_files_lazily(
    tmp_path,
) -> None:
    df_2020 = pd.DataFrame(
        [
            {
                "timestamp": pd.Timestamp("2020-01-01"),
                "outcome_value": 1.0,
            }
        ]
    )
    df_2021 = pd.DataFrame(
        [
            {
                "timestamp": pd.Timestamp("2021-01-01"),
                "outcome_value": -1.0,
            }
        ]
    )

    df_2020.to_parquet(
        tmp_path / "observations_2020.parquet",
        index=False,
    )
    df_2021.to_parquet(
        tmp_path / "observations_2021.parquet",
        index=False,
    )

    repository = ObservationCacheRepository(
        tmp_path
    )

    iterator = repository.iter_years()

    year_2020, loaded_2020 = next(iterator)
    year_2021, loaded_2021 = next(iterator)

    assert year_2020 == 2020
    assert year_2021 == 2021

    pd.testing.assert_frame_equal(
        loaded_2020,
        df_2020,
    )
    pd.testing.assert_frame_equal(
        loaded_2021,
        df_2021,
    )


def test_observation_cache_repository_reads_only_requested_columns(
    tmp_path,
) -> None:
    source = pd.DataFrame(
        [
            {
                "timestamp": pd.Timestamp("2020-01-01"),
                "outcome_value": 1.0,
                "atr": 0.25,
                "session": "asia",
                "unused_column": "not required",
            }
        ]
    )

    source.to_parquet(
        tmp_path / "observations_2020.parquet",
        index=False,
    )

    repository = ObservationCacheRepository(
        tmp_path,
        columns=(
            "timestamp",
            "outcome_value",
            "atr",
            "session",
        ),
    )

    result = repository.load_all()

    expected = source[
        [
            "timestamp",
            "outcome_value",
            "atr",
            "session",
        ]
    ]

    pd.testing.assert_frame_equal(
        result[2020],
        expected,
    )


def test_observation_cache_repository_raises_when_no_cache_files(
    tmp_path,
) -> None:
    repository = ObservationCacheRepository(
        tmp_path
    )

    try:
        repository.load_all()
    except FileNotFoundError as exc:
        assert str(tmp_path) in str(exc)
    else:
        raise AssertionError(
            "Expected FileNotFoundError"
        )
