import pandas as pd

from src.research.signals.observation_feature_extractor import (
    ObservationFeatureExtractor,
)


def test_observation_feature_extractor_expands_event_metadata():
    observations = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(["2024-01-01 10:00:00"]),
            "event_metadata": [
                {
                    "session": "asia",
                    "weekday": "Monday",
                    "atr": 1.5,
                    "atr_regime": "mid_atr",
                }
            ],
            "outcome_value": [1.0],
        }
    )

    result = ObservationFeatureExtractor().transform(observations)

    assert result.loc[0, "session"] == "asia"
    assert result.loc[0, "weekday"] == "Monday"
    assert result.loc[0, "atr"] == 1.5
    assert result.loc[0, "atr_regime"] == "mid_atr"


def test_observation_feature_extractor_preserves_existing_columns():
    observations = pd.DataFrame(
        {
            "session": ["existing"],
            "event_metadata": [{"session": "asia"}],
        }
    )

    result = ObservationFeatureExtractor().transform(observations)

    assert result.loc[0, "session"] == "existing"


def test_observation_feature_extractor_handles_missing_metadata_column():
    observations = pd.DataFrame({"outcome_value": [1.0]})

    result = ObservationFeatureExtractor().transform(observations)

    assert result.equals(observations)
    assert result is not observations
