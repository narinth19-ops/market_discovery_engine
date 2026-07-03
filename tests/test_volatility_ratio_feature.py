import pandas as pd

from src.features.volatility_ratio_feature import VolatilityRatioFeature


def test_volatility_ratio_feature():
    df = pd.DataFrame(
        {
            "atr_14": [1.0, 2.0, 4.0],
            "atr_100": [2.0, 2.0, 2.0],
        }
    )

    feature = VolatilityRatioFeature()

    result = feature.transform(df)

    expected = pd.Series(
        [0.5, 1.0, 2.0],
        name="atr_ratio_14_100",
    )

    pd.testing.assert_series_equal(
        result["atr_ratio_14_100"],
        expected,
    )


def test_feature_metadata():
    feature = VolatilityRatioFeature()

    assert feature.inputs == [
        "atr_14",
        "atr_100",
    ]

    assert feature.outputs == [
        "atr_ratio_14_100",
    ]

    assert feature.name == "volatility_ratio"
