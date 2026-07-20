from pathlib import Path

import pandas as pd

from src.research.walk_forward.artifact_quantile_state import (
    ArtifactQuantileState,
)
from src.research.walk_forward.incremental import (
    IncrementalWalkForward,
)


def test_incremental_walk_forward_uses_parkinson_artifact_boundaries(
    tmp_path: Path,
) -> None:
    artifact = tmp_path / "parkinson.json"

    artifact.write_text(
        """
{
    "feature_name": "parkinson_volatility_20",
    "quantiles": [
        0.3333333333333333,
        0.6666666666666666
    ],
    "boundaries": [
        0.3,
        0.7
    ],
    "training_years": [
        2015
    ]
}
"""
    )

    state = ArtifactQuantileState(
        artifact_path=artifact,
        source_column="parkinson_volatility_20",
        output_column="parkinson_volatility_regime",
        labels=(
            "low",
            "normal",
            "high",
        ),
    )

    engine = IncrementalWalkForward(
        parkinson_quantile_state=state,
    )

    train = pd.DataFrame(
        {
            "atr": [
                1.0,
                2.0,
            ],
            "parkinson_volatility_20": [
                0.1,
                0.9,
            ],
            "session": [
                "Asia",
                "Asia",
            ],
            "weekday": [
                "Monday",
                "Monday",
            ],
            "outcome_value": [
                1.0,
                -1.0,
            ],
        }
    )

    test = pd.DataFrame(
        {
            "atr": [
                1.0,
                2.0,
            ],
            "parkinson_volatility_20": [
                0.3,
                0.7,
            ],
            "session": [
                "Asia",
                "Asia",
            ],
            "weekday": [
                "Tuesday",
                "Tuesday",
            ],
            "outcome_value": [
                1.0,
                -1.0,
            ],
        }
    )

    engine.process_prepared_year(
        year=2015,
        observations=train,
    )

    engine.process_prepared_year(
        year=2016,
        observations=test,
    )

    result = engine.finalize()

    row = result.iloc[0]

    assert row["q1_parkinson_volatility"] == 0.3
    assert row["q2_parkinson_volatility"] == 0.7
