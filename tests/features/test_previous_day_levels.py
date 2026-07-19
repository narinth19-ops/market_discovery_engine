from __future__ import annotations

import pandas as pd

from src.features.previous_day_levels import add_previous_day_levels


def test_add_previous_day_levels_adds_previous_day_high_low_and_distance():
    df = pd.DataFrame(
        {
            "high": [10.0, 12.0, 11.0, 15.0],
            "low": [8.0, 9.0, 7.0, 13.0],
            "close": [9.0, 11.0, 14.0, 14.5],
            "atr_14": [1.0, 1.0, 2.0, 2.0],
        },
        index=pd.to_datetime(
            [
                "2024-01-01 00:00",
                "2024-01-01 01:00",
                "2024-01-02 00:00",
                "2024-01-02 01:00",
            ]
        ),
    )

    result = add_previous_day_levels(df)

    assert pd.isna(result.loc["2024-01-01 00:00", "previous_day_high"])
    assert pd.isna(result.loc["2024-01-01 00:00", "previous_day_low"])

    assert result.loc["2024-01-02 00:00", "previous_day_high"] == 12.0
    assert result.loc["2024-01-02 00:00", "previous_day_low"] == 8.0

    assert result.loc["2024-01-02 00:00", "distance_from_pdh_atr"] == 1.0
    assert result.loc["2024-01-02 00:00", "distance_from_pdl_atr"] == 3.0


def test_add_previous_day_levels_does_not_mutate_input():
    df = pd.DataFrame(
        {
            "high": [10.0],
            "low": [8.0],
            "close": [9.0],
            "atr_14": [1.0],
        },
        index=pd.to_datetime(["2024-01-01 00:00"]),
    )

    add_previous_day_levels(df)

    assert "previous_day_high" not in df.columns
    assert "distance_from_pdh_atr" not in df.columns


def test_add_previous_day_levels_adds_pdh_pdl_distance_buckets():
    df = pd.DataFrame(
        {
            "high": [10.0, 12.0, 11.0, 15.0, 16.0],
            "low": [8.0, 9.0, 7.0, 13.0, 14.0],
            "close": [9.0, 11.0, 11.0, 12.0, 14.0],
            "atr_14": [1.0, 1.0, 2.0, 2.0, 2.0],
        },
        index=pd.to_datetime(
            [
                "2024-01-01 00:00",
                "2024-01-01 01:00",
                "2024-01-02 00:00",
                "2024-01-02 01:00",
                "2024-01-02 02:00",
            ]
        ),
    )

    result = add_previous_day_levels(df)

    assert result.loc["2024-01-02 00:00", "pdh_distance_bucket"] == "below"
    assert result.loc["2024-01-02 01:00", "pdh_distance_bucket"] == "near"
    assert result.loc["2024-01-02 02:00", "pdh_distance_bucket"] == "above"

    assert result.loc["2024-01-02 00:00", "pdl_distance_bucket"] == "above"
