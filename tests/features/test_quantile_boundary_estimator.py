import pandas as pd
import pytest

from src.features.quantile_boundary_estimator import (
    QuantileBoundaryEstimator,
)


def test_quantile_boundary_estimator_returns_expected_boundaries():
    estimator = QuantileBoundaryEstimator(
        quantiles=(0.25, 0.50, 0.75),
    )

    values = pd.Series(
        [
            1.0,
            2.0,
            3.0,
            4.0,
        ]
    )

    result = estimator.fit(values)

    assert result == (
        1.75,
        2.50,
        3.25,
    )


def test_quantile_boundary_estimator_ignores_nan_values():
    estimator = QuantileBoundaryEstimator(
        quantiles=(0.50,),
    )

    values = pd.Series(
        [
            1.0,
            float("nan"),
            3.0,
        ]
    )

    result = estimator.fit(values)

    assert result == (2.0,)


def test_quantile_boundary_estimator_returns_tuple():
    estimator = QuantileBoundaryEstimator(
        quantiles=(0.50,),
    )

    result = estimator.fit(
        pd.Series(
            [
                1.0,
                2.0,
                3.0,
            ]
        )
    )

    assert isinstance(result, tuple)


def test_quantile_boundary_estimator_does_not_mutate_input():
    estimator = QuantileBoundaryEstimator(
        quantiles=(0.50,),
    )

    values = pd.Series(
        [
            1.0,
            float("nan"),
            3.0,
        ],
        name="value",
    )
    original = values.copy(deep=True)

    estimator.fit(values)

    pd.testing.assert_series_equal(values, original)


def test_quantile_boundary_estimator_is_deterministic():
    estimator = QuantileBoundaryEstimator(
        quantiles=(0.25, 0.50, 0.75),
    )

    values = pd.Series(
        [
            1.0,
            2.0,
            3.0,
            4.0,
        ]
    )

    assert estimator.fit(values) == estimator.fit(values)


def test_quantile_boundary_estimator_requires_quantiles():
    with pytest.raises(
        ValueError,
        match="quantiles must not be empty",
    ):
        QuantileBoundaryEstimator(
            quantiles=(),
        )


@pytest.mark.parametrize(
    "quantiles",
    [
        (0.0,),
        (1.0,),
        (-0.1,),
        (1.1,),
    ],
)
def test_quantile_boundary_estimator_rejects_out_of_range_quantiles(
    quantiles,
):
    with pytest.raises(
        ValueError,
        match="quantiles must be between zero and one",
    ):
        QuantileBoundaryEstimator(
            quantiles=quantiles,
        )


def test_quantile_boundary_estimator_rejects_unsorted_quantiles():
    with pytest.raises(
        ValueError,
        match="quantiles must be strictly increasing",
    ):
        QuantileBoundaryEstimator(
            quantiles=(0.75, 0.25),
        )


def test_quantile_boundary_estimator_rejects_duplicate_quantiles():
    with pytest.raises(
        ValueError,
        match="quantiles must be strictly increasing",
    ):
        QuantileBoundaryEstimator(
            quantiles=(0.50, 0.50),
        )


def test_quantile_boundary_estimator_requires_series():
    estimator = QuantileBoundaryEstimator(
        quantiles=(0.50,),
    )

    with pytest.raises(
        TypeError,
        match="values must be a pandas Series",
    ):
        estimator.fit(
            [
                1.0,
                2.0,
                3.0,
            ]
        )


def test_quantile_boundary_estimator_rejects_empty_series():
    estimator = QuantileBoundaryEstimator(
        quantiles=(0.50,),
    )

    with pytest.raises(
        ValueError,
        match="values must contain at least one non-null value",
    ):
        estimator.fit(
            pd.Series(dtype=float)
        )


def test_quantile_boundary_estimator_rejects_all_nan_series():
    estimator = QuantileBoundaryEstimator(
        quantiles=(0.50,),
    )

    with pytest.raises(
        ValueError,
        match="values must contain at least one non-null value",
    ):
        estimator.fit(
            pd.Series(
                [
                    float("nan"),
                    float("nan"),
                ]
            )
        )


def test_quantile_boundary_estimator_rejects_non_numeric_series():
    estimator = QuantileBoundaryEstimator(
        quantiles=(0.50,),
    )

    with pytest.raises(
        TypeError,
        match="values must be numeric",
    ):
        estimator.fit(
            pd.Series(
                [
                    "a",
                    "b",
                    "c",
                ]
            )
        )


def test_quantile_boundary_estimator_rejects_duplicate_boundaries():
    estimator = QuantileBoundaryEstimator(
        quantiles=(0.25, 0.50, 0.75),
    )

    with pytest.raises(
        ValueError,
        match="estimated boundaries must be strictly increasing",
    ):
        estimator.fit(
            pd.Series(
                [
                    1.0,
                    1.0,
                    1.0,
                    1.0,
                ]
            )
        )
