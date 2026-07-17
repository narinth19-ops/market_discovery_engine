from src.features.registry import create_feature, list_features
from src.features.returns_feature import ReturnsFeature
from src.features.true_range_feature import TrueRangeFeature
from src.features.atr_feature import ATRFeature


def test_list_features():
    features = list_features()

    assert "returns" in features
    assert "true_range" in features
    assert "atr" in features


def test_create_returns_feature():
    feature = create_feature("returns")

    assert isinstance(feature, ReturnsFeature)


def test_create_true_range_feature():
    feature = create_feature("true_range")

    assert isinstance(feature, TrueRangeFeature)


def test_create_atr_feature():
    feature = create_feature("atr")

    assert isinstance(feature, ATRFeature)


def test_unknown_feature_fails():
    try:
        create_feature("unknown")
    except ValueError as e:
        assert "Unknown feature" in str(e)


def test_list_features_contains_range_compression_ratio():
    features = list_features()

    assert "range_compression_ratio" in features


def test_create_range_compression_ratio_feature():
    from src.features.range_compression_ratio import (
        RangeCompressionRatioFeature,
    )

    feature = create_feature(
        "range_compression_ratio"
    )

    assert isinstance(
        feature,
        RangeCompressionRatioFeature,
    )
