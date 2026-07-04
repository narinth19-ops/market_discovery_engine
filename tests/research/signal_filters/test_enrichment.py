import pandas as pd
import pytest

from src.research.signal_filters.enrichment import enrich_observations


def test_enrich_observations_adds_session_weekday_and_atr_regime():
    observations = pd.DataFrame(
        {
            "entry_time": pd.to_datetime(
                [
                    "2024-01-01 01:00:00",
                    "2024-01-01 09:00:00",
                    "2024-01-01 14:00:00",
                    "2024-01-01 23:00:00",
                ]
            ),
            "atr": [1.0, 2.0, 3.0, 4.0],
            "r_multiple": [1.0, -1.0, 0.5, -0.5],
        }
    )

    enriched = enrich_observations(observations)

    assert enriched["session"].tolist() == [
        "asia",
        "london",
        "new_york",
        "other",
    ]
    assert enriched["weekday"].tolist() == [
        "Monday",
        "Monday",
        "Monday",
        "Monday",
    ]
    assert enriched["atr_regime"].tolist() == [
    "low_atr",
    "low_atr",
    "high_atr",
    "high_atr",
    ]

def test_enrich_observations_returns_copy():
    observations = pd.DataFrame(
        {
            "entry_time": pd.to_datetime(["2024-01-01 01:00:00"]),
            "atr": [1.0],
        }
    )

    enriched = enrich_observations(observations)

    assert enriched is not observations
    assert "session" not in observations.columns


def test_enrich_observations_requires_timestamp_column():
    observations = pd.DataFrame({"atr": [1.0]})

    with pytest.raises(KeyError):
        enrich_observations(observations)


def test_enrich_observations_requires_atr_column():
    observations = pd.DataFrame(
        {
            "entry_time": pd.to_datetime(["2024-01-01 01:00:00"]),
        }
    )

    with pytest.raises(KeyError):
        enrich_observations(observations)
