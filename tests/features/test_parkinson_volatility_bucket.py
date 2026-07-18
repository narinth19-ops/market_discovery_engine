from __future__ import annotations

import pandas as pd
import pytest

from src.features.parkinson_volatility_bucket import (
    ParkinsonVolatilityBucketFeature,
)


def test_parkinson_volatility_bucket_adds_output_column():
    df = pd.DataFrame(
        {
            "parkinson_volatility_20": [
                0.1,
                0.2,
                0.3,
                0.4,
            ]
        }
    )

    feature = ParkinsonVolatilityBucketFeature(
        boundaries=(
            0.2,
            0.3,
            0.4,
        )
    )

    result = feature.transform(df)

    assert "parkinson_volatility_bucket" in result.columns


def test_parkinson_volatility_bucket_does_not_mutate_input():
    df = pd.DataFrame(
        {
            "parkinson_volatility_20": [
                0.1,
                0.2,
            ]
        }
    )

    original_columns = df.columns.tolist()

    feature = ParkinsonVolatilityBucketFeature(
        boundaries=(
            0.2,
            0.3,
            0.4,
        )
    )

    feature.transform(df)

    assert df.columns.tolist() == original_columns


def test_parkinson_volatility_bucket_requires_source_column():
    df = pd.DataFrame(
        {
            "close": [
                100.0,
                101.0,
            ]
        }
    )

    feature = ParkinsonVolatilityBucketFeature(
        boundaries=(
            0.2,
            0.3,
            0.4,
        )
    )

    with pytest.raises(ValueError):
        feature.transform(df)


def test_parkinson_volatility_bucket_metadata():
    feature = ParkinsonVolatilityBucketFeature(
        boundaries=(
            0.2,
            0.3,
            0.4,
        )
    )

    assert feature.inputs == [
        "parkinson_volatility_20"
    ]

    assert feature.outputs == [
        "parkinson_volatility_bucket"
    ]
