import pandas as pd
import pytest

from src.features.breakout_strength_bucket import BreakoutStrengthBucketFeature


def test_breakout_strength_bucket_feature_adds_column():
    df = pd.DataFrame(
        {
            "breakout_strength": [-0.1, 0.1, 0.3, 0.7, 1.5],
        }
    )

    result = BreakoutStrengthBucketFeature().transform(df)

    assert "breakout_strength_bucket" in result.columns


def test_breakout_strength_bucket_feature_assigns_expected_buckets():
    df = pd.DataFrame(
        {
            "breakout_strength": [-0.1, 0.0, 0.1, 0.3, 0.7, 1.5],
        }
    )

    result = BreakoutStrengthBucketFeature().transform(df)

    assert result["breakout_strength_bucket"].tolist() == [
        "none",
        "none",
        "Q1",
        "Q2",
        "Q3",
        "Q4",
    ]


def test_breakout_strength_bucket_feature_keeps_missing_values_as_na():
    df = pd.DataFrame(
        {
            "breakout_strength": [None, 0.1],
        }
    )

    result = BreakoutStrengthBucketFeature().transform(df)

    assert pd.isna(result.loc[0, "breakout_strength_bucket"])
    assert result.loc[1, "breakout_strength_bucket"] == "Q1"


def test_breakout_strength_bucket_feature_does_not_mutate_original_dataframe():
    df = pd.DataFrame(
        {
            "breakout_strength": [0.1, 0.3],
        }
    )

    BreakoutStrengthBucketFeature().transform(df)

    assert "breakout_strength_bucket" not in df.columns


def test_breakout_strength_bucket_feature_raises_error_when_required_columns_missing():
    df = pd.DataFrame({"close": [100.0, 101.0]})

    with pytest.raises(ValueError, match="Missing required columns"):
        BreakoutStrengthBucketFeature().transform(df)
