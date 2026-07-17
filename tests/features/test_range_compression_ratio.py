from __future__ import annotations

import pandas as pd
import pytest

from src.features.range_compression_ratio import (
    RangeCompressionRatioFeature,
)


def test_range_compression_ratio_calculates_correctly():
    df = pd.DataFrame(
        {
            "high": [110, 120, 130],
            "low": [100, 100, 110],
        }
    )

    feature = RangeCompressionRatioFeature(
        window=2,
    )

    result = feature.transform(df)

    column = "range_compression_ratio_2"

    assert column in result.columns
    assert result[column].iloc[1] == pytest.approx(20 / 15)
    assert result[column].iloc[2] == pytest.approx(20 / 20)


def test_range_compression_ratio_requires_columns():
    feature = RangeCompressionRatioFeature()

    with pytest.raises(ValueError):
        feature.transform(
            pd.DataFrame(
                {
                    "high": [1, 2],
                }
            )
        )


def test_range_compression_ratio_invalid_window():
    with pytest.raises(ValueError):
        RangeCompressionRatioFeature(
            window=1,
        )
