from __future__ import annotations

import pandas as pd
import pytest

from src.features.previous_day_high_rejection import (
    PreviousDayHighRejectionFeature,
)


def test_previous_day_high_rejection_feature_metadata():
    feature = PreviousDayHighRejectionFeature()

    assert feature.name == "previous_day_high_rejection"
    assert feature.inputs == ["high", "close", "previous_day_high"]
    assert feature.outputs == ["previous_day_high_rejection"]


def test_previous_day_high_rejection_feature_adds_output_column():
    df = pd.DataFrame(
        {
            "high": [101.0],
            "close": [99.0],
            "previous_day_high": [100.0],
        }
    )

    result = PreviousDayHighRejectionFeature().transform(df)

    assert "previous_day_high_rejection" in result.columns


def test_previous_day_high_rejection_is_true_when_price_breaks_and_closes_below_level():
    df = pd.DataFrame(
        {
            "high": [101.0],
            "close": [99.0],
            "previous_day_high": [100.0],
        }
    )

    result = PreviousDayHighRejectionFeature().transform(df)

    assert result.loc[0, "previous_day_high_rejection"] == True


@pytest.mark.parametrize(
    ("high", "close", "previous_day_high"),
    [
        (100.0, 99.0, 100.0),
        (99.0, 98.0, 100.0),
        (101.0, 100.0, 100.0),
        (101.0, 101.0, 100.0),
    ],
)
def test_previous_day_high_rejection_is_false_when_event_definition_is_not_met(
    high: float,
    close: float,
    previous_day_high: float,
):
    df = pd.DataFrame(
        {
            "high": [high],
            "close": [close],
            "previous_day_high": [previous_day_high],
        }
    )

    result = PreviousDayHighRejectionFeature().transform(df)

    assert result.loc[0, "previous_day_high_rejection"] == False


def test_previous_day_high_rejection_is_false_when_previous_day_high_is_missing():
    df = pd.DataFrame(
        {
            "high": [101.0],
            "close": [99.0],
            "previous_day_high": [float("nan")],
        }
    )

    result = PreviousDayHighRejectionFeature().transform(df)

    assert result.loc[0, "previous_day_high_rejection"] == False


def test_previous_day_high_rejection_feature_does_not_mutate_input():
    df = pd.DataFrame(
        {
            "high": [101.0],
            "close": [99.0],
            "previous_day_high": [100.0],
        }
    )

    PreviousDayHighRejectionFeature().transform(df)

    assert "previous_day_high_rejection" not in df.columns


def test_previous_day_high_rejection_feature_preserves_index():
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "high": [101.0, 99.0],
            "close": [99.0, 98.0],
            "previous_day_high": [100.0, 100.0],
        },
        index=index,
    )

    result = PreviousDayHighRejectionFeature().transform(df)

    pd.testing.assert_index_equal(result.index, index)


def test_previous_day_high_rejection_feature_raises_when_input_is_missing():
    df = pd.DataFrame(
        {
            "high": [101.0],
            "close": [99.0],
        }
    )

    with pytest.raises(ValueError, match="Missing required columns"):
        PreviousDayHighRejectionFeature().transform(df)
