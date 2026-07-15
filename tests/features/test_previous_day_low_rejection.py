from __future__ import annotations

import pandas as pd
import pytest

from src.features.previous_day_low_rejection import (
    PreviousDayLowRejectionFeature,
)


def test_previous_day_low_rejection_feature_metadata():
    feature = PreviousDayLowRejectionFeature()

    assert feature.name == "previous_day_low_rejection"
    assert feature.inputs == ["low", "close", "previous_day_low"]
    assert feature.outputs == ["previous_day_low_rejection"]


def test_previous_day_low_rejection_feature_adds_output_column():
    df = pd.DataFrame(
        {
            "low": [99.0],
            "close": [101.0],
            "previous_day_low": [100.0],
        }
    )

    result = PreviousDayLowRejectionFeature().transform(df)

    assert "previous_day_low_rejection" in result.columns


def test_previous_day_low_rejection_is_true_when_price_breaks_and_closes_above_level():
    df = pd.DataFrame(
        {
            "low": [99.0],
            "close": [101.0],
            "previous_day_low": [100.0],
        }
    )

    result = PreviousDayLowRejectionFeature().transform(df)

    assert result.loc[0, "previous_day_low_rejection"] == True


@pytest.mark.parametrize(
    ("low", "close", "previous_day_low"),
    [
        (100.0, 101.0, 100.0),
        (101.0, 102.0, 100.0),
        (99.0, 100.0, 100.0),
        (99.0, 99.0, 100.0),
    ],
)
def test_previous_day_low_rejection_is_false_when_event_definition_is_not_met(
    low: float,
    close: float,
    previous_day_low: float,
):
    df = pd.DataFrame(
        {
            "low": [low],
            "close": [close],
            "previous_day_low": [previous_day_low],
        }
    )

    result = PreviousDayLowRejectionFeature().transform(df)

    assert result.loc[0, "previous_day_low_rejection"] == False


def test_previous_day_low_rejection_is_false_when_previous_day_low_is_missing():
    df = pd.DataFrame(
        {
            "low": [99.0],
            "close": [101.0],
            "previous_day_low": [float("nan")],
        }
    )

    result = PreviousDayLowRejectionFeature().transform(df)

    assert result.loc[0, "previous_day_low_rejection"] == False


def test_previous_day_low_rejection_feature_does_not_mutate_input():
    df = pd.DataFrame(
        {
            "low": [99.0],
            "close": [101.0],
            "previous_day_low": [100.0],
        }
    )

    PreviousDayLowRejectionFeature().transform(df)

    assert "previous_day_low_rejection" not in df.columns


def test_previous_day_low_rejection_feature_preserves_index():
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "low": [99.0, 101.0],
            "close": [101.0, 102.0],
            "previous_day_low": [100.0, 100.0],
        },
        index=index,
    )

    result = PreviousDayLowRejectionFeature().transform(df)

    pd.testing.assert_index_equal(result.index, index)


def test_previous_day_low_rejection_feature_raises_when_input_is_missing():
    df = pd.DataFrame(
        {
            "low": [99.0],
            "close": [101.0],
        }
    )

    with pytest.raises(ValueError, match="Missing required columns"):
        PreviousDayLowRejectionFeature().transform(df)
