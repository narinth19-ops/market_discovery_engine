from __future__ import annotations

import pandas as pd
import pytest

from src.features.body_ratio import BodyRatioFeature


def test_body_ratio_feature_metadata():
    feature = BodyRatioFeature()

    assert feature.name == "body_ratio"
    assert feature.inputs == ["body_size", "candle_range"]
    assert feature.outputs == ["body_ratio"]


def test_body_ratio_feature_adds_output_column():
    df = pd.DataFrame(
        {
            "body_size": [4.0],
            "candle_range": [10.0],
        }
    )

    result = BodyRatioFeature().transform(df)

    assert "body_ratio" in result.columns


@pytest.mark.parametrize(
    ("body_size", "candle_range", "expected"),
    [
        (4.0, 10.0, 0.4),
        (0.0, 10.0, 0.0),
        (10.0, 10.0, 1.0),
        (12.0, 10.0, 1.2),
        (-1.0, 10.0, -0.1),
    ],
)
def test_body_ratio_feature_calculates_ratio_without_clipping(
    body_size: float,
    candle_range: float,
    expected: float,
):
    df = pd.DataFrame(
        {
            "body_size": [body_size],
            "candle_range": [candle_range],
        }
    )

    result = BodyRatioFeature().transform(df)

    assert result.loc[0, "body_ratio"] == pytest.approx(expected)


@pytest.mark.parametrize(
    ("body_size", "candle_range"),
    [
        (4.0, 0.0),
        (4.0, -1.0),
        (float("nan"), 10.0),
        (4.0, float("nan")),
    ],
)
def test_body_ratio_feature_is_missing_when_ratio_is_not_defined(
    body_size: float,
    candle_range: float,
):
    df = pd.DataFrame(
        {
            "body_size": [body_size],
            "candle_range": [candle_range],
        }
    )

    result = BodyRatioFeature().transform(df)

    assert pd.isna(result.loc[0, "body_ratio"])


def test_body_ratio_feature_does_not_mutate_input():
    df = pd.DataFrame(
        {
            "body_size": [4.0],
            "candle_range": [10.0],
        }
    )

    BodyRatioFeature().transform(df)

    assert "body_ratio" not in df.columns


def test_body_ratio_feature_preserves_index():
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "body_size": [4.0, 2.0],
            "candle_range": [10.0, 5.0],
        },
        index=index,
    )

    result = BodyRatioFeature().transform(df)

    pd.testing.assert_index_equal(result.index, index)


@pytest.mark.parametrize(
    "columns",
    [
        {"body_size": [4.0]},
        {"candle_range": [10.0]},
    ],
)
def test_body_ratio_feature_raises_when_input_is_missing(
    columns: dict[str, list[float]],
):
    df = pd.DataFrame(columns)

    with pytest.raises(ValueError, match="Missing required columns"):
        BodyRatioFeature().transform(df)
