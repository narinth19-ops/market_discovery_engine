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
            "session": [
                "NewYork",
                "NewYork",
                "London",
            ],
            "outcome_value": [
                1.0,
                -1.0,
                0.5,
            ],
        }
    )

    cache_file = (
        Path(tmp_path)
        / "observations_2025.parquet"
    )

    observations.to_parquet(
        cache_file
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
            "session": [
                "London",
                "Asia",
                "London",
            ],
            "outcome_value": [
                1.0,
                -1.0,
                0.5,
            ],
        }
    )

    cache_file = (
        Path(tmp_path)
        / "observations_2025.parquet"
    )

    observations.to_parquet(
        cache_file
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
