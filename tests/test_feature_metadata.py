from src.features.atr_feature import ATRFeature
from src.features.returns_feature import ReturnsFeature
from src.features.true_range_feature import TrueRangeFeature


def test_returns_metadata():
    feature = ReturnsFeature()

    assert feature.name == "returns"
    assert feature.inputs == ["close"]
    assert feature.outputs == ["return", "log_return"]
    assert isinstance(feature.description, str)


def test_true_range_metadata():
    feature = TrueRangeFeature()

    assert feature.name == "true_range"
    assert feature.inputs == ["high", "low", "close"]
    assert feature.outputs == ["true_range"]
    assert isinstance(feature.description, str)


def test_atr_metadata():
    feature = ATRFeature(period=14)

    assert feature.name == "atr"
    assert feature.inputs == ["high", "low", "close"]
    assert feature.outputs == ["atr_14"]
    assert isinstance(feature.description, str)
