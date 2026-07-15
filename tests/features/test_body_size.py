from __future__ import annotations

import pandas as pd
import pytest

from src.features.body_size import BodySizeFeature


def test_body_size_feature_metadata():
    feature = BodySizeFeature()

    assert feature.name == "body_size"
    assert feature.inputs == ["open", "close"]
    assert feature.outputs == ["body_size"]


def test_body_size_feature_adds_output_column():
    df = pd.DataFrame(
        {
            "open": [100.0],
            "close": [105.0],
        }
    )

    result = BodySizeFeature().transform(df)

    assert "body_size" in result.columns


@pytest.mark.parametrize(
    ("open_price", "close_price", "expected"),
    [
        (100.0, 105.0, 5.0),
        (105.0, 100.0, 5.0),
        (100.0, 100.0, 0.0),
    ],
)
def test_body_size_feature_calculates_absolute_open_close_distance(
    open_price: float,
    close_price: float,
    expected: float,
):
    df = pd.DataFrame(
        {
            "open": [open_price],
            "close": [close_price],
        }
    )

    result = BodySizeFeature().transform(df)

    assert result.loc[0, "body_size"] == pytest.approx(expected)


def test_body_size_feature_is_never_negative():
    df = pd.DataFrame(
        {
            "open": [100.0, 105.0, 100.0],
            "close": [105.0, 100.0, 100.0],
        }
    )

    result = BodySizeFeature().transform(df)

    assert (result["body_size"].dropna() >= 0).all()


@pytest.mark.parametrize(
    ("open_price", "close_price"),
    [
        (float("nan"), 105.0),
        (100.0, float("nan")),
    ],
)
def test_body_size_feature_keeps_missing_inputs_as_missing(
    open_price: float,
    close_price: float,
):
    df = pd.DataFrame(
        {
            "open": [open_price],
            "close": [close_price],
        }
    )

    result = BodySizeFeature().transform(df)

    assert pd.isna(result.loc[0, "body_size"])


def test_body_size_feature_does_not_mutate_input():
    df = pd.DataFrame(
        {
            "open": [100.0],
            "close": [105.0],
        }
    )

    BodySizeFeature().transform(df)

    assert "body_size" not in df.columns


def test_body_size_feature_preserves_index():
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "open": [100.0, 105.0],
            "close": [105.0, 102.0],
        },
        index=index,
    )

    result = BodySizeFeature().transform(df)

    pd.testing.assert_index_equal(result.index, index)


@pytest.mark.parametrize(
    "columns",
    [
        {"open": [100.0]},
        {"close": [105.0]},
    ],
)
def test_body_size_feature_raises_when_input_is_missing(
    columns: dict[str, list[float]],
):
    df = pd.DataFrame(columns)

    with pytest.raises(ValueError, match="Missing required columns"):
        BodySizeFeature().transform(df)
