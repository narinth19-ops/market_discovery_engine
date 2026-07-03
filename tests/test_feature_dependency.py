import pandas as pd
import pytest

from src.features.atr_feature import ATRFeature
from src.features.errors import FeatureDependencyError
from src.features.pipeline import FeaturePipeline
from src.features.returns_feature import ReturnsFeature


def test_pipeline_raises_when_required_columns_missing():
    df = pd.DataFrame(
        {
            "close": [100, 101, 102],
        }
    )

    pipeline = FeaturePipeline(
        [
            ATRFeature(),
        ]
    )

    with pytest.raises(FeatureDependencyError):
        pipeline.transform(df)


def test_pipeline_runs_when_required_columns_exist():
    df = pd.DataFrame(
        {
            "high": [110, 111, 112],
            "low": [100, 101, 102],
            "close": [105, 106, 107],
        }
    )

    pipeline = FeaturePipeline(
        [
            ATRFeature(),
        ]
    )

    out = pipeline.transform(df)

    assert "atr_14" in out.columns


def test_pipeline_allows_returns_with_close_only():
    df = pd.DataFrame(
        {
            "close": [100, 101, 102],
        }
    )

    pipeline = FeaturePipeline(
        [
            ReturnsFeature(),
        ]
    )

    out = pipeline.transform(df)

    assert "return" in out.columns
    assert "log_return" in out.columns
