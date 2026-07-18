from __future__ import annotations

import pandas as pd

from src.research.observations.repository import (
    ObservationCacheRepository,
)
from src.research.readiness.cache_check import (
    ObservationCacheReadinessCheck,
)


def test_cache_check_passes_with_complete_years_and_columns(
    tmp_path,
) -> None:
    frame = pd.DataFrame(
        [
            {
                "outcome_value": 1.0,
                "session": "London",
            }
        ]
    )

    frame.to_parquet(
        tmp_path / "observations_2020.parquet",
        index=False,
    )

    repository = ObservationCacheRepository(
        tmp_path,
        columns=(
            "outcome_value",
            "session",
        ),
    )

    result = ObservationCacheReadinessCheck().validate(
        repository=repository,
        required_years=(2020,),
        required_columns=(
            "outcome_value",
            "session",
        ),
    )

    assert result.passed is True


def test_cache_check_reports_missing_years(
    tmp_path,
) -> None:
    frame = pd.DataFrame(
        [
            {
                "outcome_value": 1.0,
            }
        ]
    )

    frame.to_parquet(
        tmp_path / "observations_2020.parquet",
        index=False,
    )

    repository = ObservationCacheRepository(
        tmp_path,
    )

    result = ObservationCacheReadinessCheck().validate(
        repository=repository,
        required_years=(2020, 2021),
        required_columns=(
            "outcome_value",
        ),
    )

    assert result.missing_years == (2021,)
    assert result.passed is False


def test_cache_check_reports_missing_columns(
    tmp_path,
) -> None:
    frame = pd.DataFrame(
        [
            {
                "outcome_value": 1.0,
            }
        ]
    )

    frame.to_parquet(
        tmp_path / "observations_2020.parquet",
        index=False,
    )

    repository = ObservationCacheRepository(
        tmp_path,
    )

    result = ObservationCacheReadinessCheck().validate(
        repository=repository,
        required_years=(2020,),
        required_columns=(
            "outcome_value",
            "session",
        ),
    )

    assert result.missing_columns == (
        "session",
    )
    assert result.passed is False
