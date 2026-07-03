import pandas as pd

from src.features.binary_feature import BinaryFeature


class RatioFeature(BinaryFeature):
    @property
    def name(self) -> str:
        return "ratio"

    def compute(
        self,
        left: pd.Series,
        right: pd.Series,
    ) -> pd.Series:
        return left / right


def test_binary_feature_transform():
    df = pd.DataFrame(
        {
            "a": [1.0, 2.0, 4.0],
            "b": [2.0, 2.0, 2.0],
        }
    )

    feature = RatioFeature(
        left_column="a",
        right_column="b",
        output_column="a_b_ratio",
    )

    result = feature.transform(df)

    expected = pd.Series([0.5, 1.0, 2.0], name="a_b_ratio")

    pd.testing.assert_series_equal(result["a_b_ratio"], expected)


def test_binary_feature_inputs_outputs():
    feature = RatioFeature(
        left_column="atr_14",
        right_column="atr_100",
        output_column="atr_ratio_14_100",
    )

    assert feature.inputs == ["atr_14", "atr_100"]
    assert feature.outputs == ["atr_ratio_14_100"]


def test_binary_feature_missing_input_column():
    df = pd.DataFrame(
        {
            "a": [1.0, 2.0],
        }
    )

    feature = RatioFeature(
        left_column="a",
        right_column="b",
        output_column="ratio",
    )

    try:
        feature.transform(df)
    except ValueError as error:
        assert "b" in str(error)
    else:
        raise AssertionError("Expected ValueError")
