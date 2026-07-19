from pathlib import Path

import pandas as pd

from src.research.observations.repository import (
    ObservationCacheRepository,
)
from src.research.statistics.validation.pipeline_runner import (
    StatisticalValidationPipelineRunner,
)


def test_pipeline_runner_returns_validation_dataframe(
    tmp_path,
):
    observations = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2025-01-01 14:00:00",
                    "2025-01-01 14:01:00",
                    "2025-01-01 09:00:00",
                ]
            ),
            "atr": [
                10.0,
                10.0,
                10.0,
            ],
            "weekday": [
                "Wednesday",
                "Wednesday",
                "Wednesday",
            ],
            "session": [
                "new_york",
                "new_york",
                "london",
            ],
            "outcome_value": [
                1.0,
                -1.0,
                0.5,
            ],
            "outcome_metadata": [
                {"atr": 10.0},
                {"atr": 10.0},
                {"atr": 10.0},
            ],
        }
    )

    cache_dir = Path(tmp_path)

    observations.to_parquet(
        cache_dir / "observations_2024.parquet"
    )

    observations.to_parquet(
        cache_dir / "observations_2025.parquet"
    )

    results = pd.DataFrame(
        {
            "candidate": [
                "session=NewYork"
            ],
        }
    )

    repository = ObservationCacheRepository(
        Path(tmp_path)
    )

    runner = StatisticalValidationPipelineRunner()

    output = runner.run(
        results,
        repository,
    )

    assert isinstance(
        output,
        pd.DataFrame,
    )

    assert "candidate" in output.columns

    assert output.iloc[0]["candidate"] == (
        "session=NewYork"
    )


def test_pipeline_runner_streams_repository_years(
    tmp_path,
):
    observations = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2025-01-01 09:00:00",
                    "2025-01-01 02:00:00",
                    "2025-01-01 10:00:00",
                ]
            ),
            "atr": [
                10.0,
                10.0,
                10.0,
            ],
            "weekday": [
                "Wednesday",
                "Wednesday",
                "Wednesday",
            ],
            "session": [
                "london",
                "asia",
                "london",
            ],
            "outcome_value": [
                1.0,
                -1.0,
                0.5,
            ],
            "outcome_metadata": [
                {"atr": 10.0},
                {"atr": 10.0},
                {"atr": 10.0},
            ],
        }
    )

    cache_dir = Path(tmp_path)

    observations.to_parquet(
        cache_dir / "observations_2024.parquet"
    )

    observations.to_parquet(
        cache_dir / "observations_2025.parquet"
    )

    ranking = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
        }
    )

    repository = ObservationCacheRepository(
        Path(tmp_path)
    )

    result = StatisticalValidationPipelineRunner().run(
        ranking,
        repository,
    )

    assert result.iloc[0]["candidate"] == (
        "session=London"
    )

    assert result.iloc[0]["sample_size"] == 2
