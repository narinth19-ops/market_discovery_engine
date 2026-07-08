import pandas as pd
import pytest

from src.features.breakout_strength import BreakoutStrengthFeature


def test_breakout_strength_feature_adds_column():
    df = pd.DataFrame(
        {
            "high": [100.0, 105.0, 110.0],
            "close": [102.0, 108.0, 111.0],
            "atr_14": [2.0, 2.0, 4.0],
        }
    )

    result = BreakoutStrengthFeature().transform(df)

    assert "breakout_strength" in result.columns


def test_breakout_strength_feature_calculates_strength_against_previous_high():
    df = pd.DataFrame(
        {
            "high": [100.0, 105.0, 110.0],
            "close": [102.0, 108.0, 111.0],
            "atr_14": [2.0, 2.0, 4.0],
        }
    )

    result = BreakoutStrengthFeature().transform(df)

    assert pd.isna(result.loc[0, "breakout_strength"])
    assert result.loc[1, "breakout_strength"] == pytest.approx(4.0)
    assert result.loc[2, "breakout_strength"] == pytest.approx(1.5)


def test_breakout_strength_feature_handles_zero_atr_as_nan():
    df = pd.DataFrame(
        {
            "high": [100.0, 105.0],
            "close": [102.0, 108.0],
            "atr_14": [2.0, 0.0],
        }
    )

    result = BreakoutStrengthFeature().transform(df)

    assert pd.isna(result.loc[1, "breakout_strength"])


def test_breakout_strength_feature_does_not_mutate_original_dataframe():
    df = pd.DataFrame(
        {
            "high": [100.0, 105.0],
            "close": [102.0, 108.0],
            "atr_14": [2.0, 2.0],
        }
    )

    BreakoutStrengthFeature().transform(df)

    assert "breakout_strength" not in df.columns


def test_breakout_strength_feature_raises_error_when_required_columns_missing():
    df = pd.DataFrame(
        {
            "high": [100.0, 105.0],
            "close": [102.0, 108.0],
        }
    )

    with pytest.raises(ValueError, match="Missing required columns"):
        BreakoutStrengthFeature().transform(df)
