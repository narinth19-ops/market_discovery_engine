import pandas as pd
import pytest

from src.features.quantile_bucket import QuantileBucketFeature


def test_quantile_bucket_adds_bucket_column_using_fixed_boundaries():
    frame = pd.DataFrame(
        {
            "value": [
                -2.0,
                -1.0,
                -0.5,
                0.0,
                0.5,
                1.0,
                2.0,
            ],
        }
    )

    feature = QuantileBucketFeature(
        source_column="value",
        output_column="value_bucket",
        boundaries=(-1.0, 0.0, 1.0),
        labels=("Q1", "Q2", "Q3", "Q4"),
    )

    result = feature.transform(frame)

    assert result["value_bucket"].tolist() == [
        "Q1",
        "Q1",
        "Q2",
        "Q2",
        "Q3",
        "Q3",
        "Q4",
    ]


def test_quantile_bucket_preserves_nan_values():
    frame = pd.DataFrame(
        {
            "value": [
                -2.0,
                float("nan"),
                2.0,
            ],
        }
    )

    feature = QuantileBucketFeature(
        source_column="value",
        output_column="value_bucket",
        boundaries=(0.0,),
        labels=("low", "high"),
    )

    result = feature.transform(frame)

    assert result.loc[0, "value_bucket"] == "low"
    assert pd.isna(result.loc[1, "value_bucket"])
    assert result.loc[2, "value_bucket"] == "high"


def test_quantile_bucket_preserves_index():
    frame = pd.DataFrame(
        {"value": [-1.0, 1.0]},
        index=[10, 20],
    )

    feature = QuantileBucketFeature(
        source_column="value",
        output_column="value_bucket",
        boundaries=(0.0,),
        labels=("low", "high"),
    )

    result = feature.transform(frame)

    assert result.index.tolist() == [10, 20]


def test_quantile_bucket_does_not_mutate_input_frame():
    frame = pd.DataFrame(
        {
            "value": [
                -1.0,
                1.0,
            ],
        }
    )
    original = frame.copy(deep=True)

    feature = QuantileBucketFeature(
        source_column="value",
        output_column="value_bucket",
        boundaries=(0.0,),
        labels=("low", "high"),
    )

    feature.transform(frame)

    pd.testing.assert_frame_equal(frame, original)


def test_quantile_bucket_exposes_feature_metadata():
    feature = QuantileBucketFeature(
        source_column="rolling_mean_z_score",
        output_column="rolling_mean_z_score_bucket",
        boundaries=(-1.0, 0.0, 1.0),
        labels=("Q1", "Q2", "Q3", "Q4"),
    )

    assert feature.name == "rolling_mean_z_score_bucket"
    assert feature.inputs == ["rolling_mean_z_score"]
    assert feature.outputs == ["rolling_mean_z_score_bucket"]
    assert feature.description


def test_quantile_bucket_rejects_unsorted_boundaries():
    with pytest.raises(
        ValueError,
        match="boundaries must be strictly increasing",
    ):
        QuantileBucketFeature(
            source_column="value",
            output_column="value_bucket",
            boundaries=(1.0, 0.0),
            labels=("Q1", "Q2", "Q3"),
        )


def test_quantile_bucket_rejects_duplicate_boundaries():
    with pytest.raises(
        ValueError,
        match="boundaries must be strictly increasing",
    ):
        QuantileBucketFeature(
            source_column="value",
            output_column="value_bucket",
            boundaries=(0.0, 0.0),
            labels=("Q1", "Q2", "Q3"),
        )


def test_quantile_bucket_rejects_incorrect_label_count():
    with pytest.raises(
        ValueError,
        match="labels must contain exactly one more item than boundaries",
    ):
        QuantileBucketFeature(
            source_column="value",
            output_column="value_bucket",
            boundaries=(-1.0, 0.0, 1.0),
            labels=("Q1", "Q2", "Q3"),
        )


def test_quantile_bucket_requires_at_least_one_boundary():
    with pytest.raises(
        ValueError,
        match="boundaries must not be empty",
    ):
        QuantileBucketFeature(
            source_column="value",
            output_column="value_bucket",
            boundaries=(),
            labels=("Q1",),
        )


def test_quantile_bucket_raises_key_error_when_source_column_is_missing():
    frame = pd.DataFrame(
        {
            "other_value": [
                -1.0,
                1.0,
            ],
        }
    )

    feature = QuantileBucketFeature(
        source_column="value",
        output_column="value_bucket",
        boundaries=(0.0,),
        labels=("low", "high"),
    )

    with pytest.raises(KeyError, match="value"):
        feature.transform(frame)
