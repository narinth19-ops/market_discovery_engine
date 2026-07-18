from pathlib import Path

import pandas as pd
import pytest

from src.research.walk_forward.artifact_quantile_state import (
    ArtifactQuantileState,
)


def test_artifact_quantile_state_transforms_using_saved_boundaries(
    tmp_path,
):
    artifact = tmp_path / "boundary.json"

    artifact.write_text(
        """
{
    "feature_name": "parkinson_volatility_20",
    "quantiles": [0.25, 0.5, 0.75],
    "boundaries": [1.0, 2.0, 3.0],
    "training_years": [2015, 2024]
}
"""
    )

    state = ArtifactQuantileState(
        artifact_path=artifact,
        source_column="parkinson_volatility_20",
        output_column="parkinson_volatility_regime",
        labels=(
            "low",
            "mid_low",
            "mid_high",
            "high",
        ),
    )

    frame = pd.DataFrame(
        {
            "parkinson_volatility_20": [
                0.5,
                1.5,
                2.5,
                4.0,
            ]
        }
    )

    result = state.transform(frame)

    assert result[
        "parkinson_volatility_regime"
    ].tolist() == [
        "low",
        "mid_low",
        "mid_high",
        "high",
    ]


def test_artifact_quantile_state_requires_artifact(
    tmp_path,
):
    with pytest.raises(FileNotFoundError):
        ArtifactQuantileState(
            artifact_path=tmp_path / "missing.json",
            source_column="value",
            output_column="bucket",
            labels=(
                "low",
                "high",
            ),
        )


def test_artifact_quantile_state_exposes_boundaries(
    tmp_path,
):

    artifact = tmp_path / "boundary.json"

    artifact.write_text(
        """
{
    "feature_name": "parkinson_volatility_20",
    "quantiles": [0.25, 0.5, 0.75],
    "boundaries": [1.0, 2.0, 3.0],
    "training_years": [2015, 2024]
}
"""
    )

    state = ArtifactQuantileState(
        artifact_path=artifact,
        source_column="parkinson_volatility_20",
        output_column="parkinson_volatility_regime",
        labels=(
            "low",
            "mid_low",
            "mid_high",
            "high",
        ),
    )

    assert state.boundaries == (
        1.0,
        2.0,
        3.0,
    )
