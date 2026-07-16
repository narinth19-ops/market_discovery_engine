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


def test_observation_feature_extractor_preserves_frozen_liquidity_bucket_schema():
    observations = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00:00",
                    "2024-01-01 11:00:00",
                ]
            ),
            "event_metadata": [
                {
                    "previous_day_high_sweep_distance_bucket": "Q2",
                    "previous_day_low_sweep_distance_bucket": "Q1",
                    "previous_day_high_recovery_distance_bucket": "Q3",
                    "previous_day_low_recovery_distance_bucket": "Q1",
                },
                {},
            ],
            "outcome_value": [1.0, -1.0],
        }
    )

    result = ObservationFeatureExtractor().transform(observations)

    expected_columns = [
        "previous_day_high_sweep_distance_bucket",
        "previous_day_low_sweep_distance_bucket",
        "previous_day_high_recovery_distance_bucket",
        "previous_day_low_recovery_distance_bucket",
    ]

    for column in expected_columns:
        assert column in result.columns

    assert (
        result.loc[
            0,
            "previous_day_high_sweep_distance_bucket",
        ]
        == "Q2"
    )
    assert (
        result.loc[
            0,
            "previous_day_low_sweep_distance_bucket",
        ]
        == "Q1"
    )
    assert (
        result.loc[
            0,
            "previous_day_high_recovery_distance_bucket",
        ]
        == "Q3"
    )
    assert (
        result.loc[
            0,
            "previous_day_low_recovery_distance_bucket",
        ]
        == "Q1"
    )

    for column in expected_columns:
        assert result.loc[1, column] == "none"


def test_observation_feature_extractor_preserves_frozen_liquidity_distance_schema():
    observations = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00:00",
                    "2024-01-01 11:00:00",
                ]
            ),
            "event_metadata": [
                {},
                {},
            ],
            "outcome_value": [1.0, -1.0],
        }
    )

    result = ObservationFeatureExtractor().transform(observations)

    expected_columns = [
        "previous_day_high_sweep_distance",
        "previous_day_low_sweep_distance",
        "previous_day_high_recovery_distance",
        "previous_day_low_recovery_distance",
    ]

    for column in expected_columns:
        assert column in result.columns
        assert result[column].isna().all()


def test_observation_feature_extractor_preserves_frozen_liquidity_rejection_schema():
    observations = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00:00",
                    "2024-01-01 11:00:00",
                ]
            ),
            "event_metadata": [
                {},
                {},
            ],
            "outcome_value": [1.0, -1.0],
        }
    )

    result = ObservationFeatureExtractor().transform(observations)

    expected_columns = [
        "previous_day_high_rejection",
        "previous_day_low_rejection",
    ]

    for column in expected_columns:
        assert column in result.columns
        assert result[column].eq(False).all()

def test_observation_feature_extractor_adds_seasonality_columns() -> None:
    observations = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 01:00:00",
                    "2024-01-08 09:00:00",
                    "2024-12-31 22:00:00",
                ]
            ),
            "event_metadata": [{}, {}, {}],
            "outcome_value": [1.0, -1.0, 0.5],
        }
    )

    result = ObservationFeatureExtractor().transform(
        observations
    )

    expected = pd.DataFrame(
        {
            "hour_of_day": [1, 9, 22],
            "hour_bucket": [0, 2, 5],
            "day_of_month": [1, 8, 31],
            "week_of_month": [1, 2, 5],
            "month": [1, 1, 12],
        }
    )

    pd.testing.assert_frame_equal(
        result[
            [
                "hour_of_day",
                "hour_bucket",
                "day_of_month",
                "week_of_month",
                "month",
            ]
        ],
        expected,
    )
