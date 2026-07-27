import math

import pytest

from src.research.statistics.exact_paired_sign_flip import (
    ExactPairedSignFlipTest,
    ExactPairedSignFlipResult,
)


def test_exact_paired_sign_flip_is_deterministic_and_sign_symmetric() -> None:
    test = ExactPairedSignFlipTest()
    differences = [1.0, 2.0, 4.0]

    first = test.compute(differences)
    repeated = test.compute(differences)
    reversed_signs = test.compute(
        [-difference for difference in differences]
    )

    assert first == repeated
    assert first.p_value == reversed_signs.p_value


def test_exact_paired_sign_flip_matches_known_enumeration() -> None:
    result = ExactPairedSignFlipTest().compute(
        [1.0, 2.0, 4.0]
    )

    assert result == ExactPairedSignFlipResult(
        statistic=pytest.approx(7.0 / 3.0),
        p_value=0.25,
        permutation_count=8,
        fold_count=3,
    )


def test_exact_paired_sign_flip_is_order_invariant() -> None:
    test = ExactPairedSignFlipTest()

    assert test.compute(
        [1.0, -3.0, 2.0, 2.0]
    ) == test.compute(
        [2.0, 1.0, 2.0, -3.0]
    )


@pytest.mark.parametrize(
    ("differences", "expected_statistic", "expected_p_value"),
    [
        ([0.0, 0.0, 0.0], 0.0, 1.0),
        ([2.0], 2.0, 1.0),
        ([2.0, 2.0, 2.0], 2.0, 0.25),
        ([-2.0, -2.0, -2.0], -2.0, 0.25),
        ([1.0, -1.0], 0.0, 1.0),
        ([1.0, 1.0, -1.0], 1.0 / 3.0, 1.0),
        ([1e-300, 2e-300], 1.5e-300, 0.5),
        ([1e308, 1e308], 1e308, 0.5),
    ],
)
def test_exact_paired_sign_flip_handles_numerical_cases(
    differences: list[float],
    expected_statistic: float,
    expected_p_value: float,
) -> None:
    result = ExactPairedSignFlipTest().compute(
        differences
    )

    assert result.statistic == pytest.approx(
        expected_statistic
    )
    assert result.p_value == expected_p_value


def test_exact_paired_sign_flip_resolves_floating_ties_exactly() -> None:
    result = ExactPairedSignFlipTest().compute(
        [0.1, 0.1, -0.1]
    )

    assert result.p_value == 1.0


def test_exact_paired_sign_flip_supports_version_one_fold_count() -> None:
    result = ExactPairedSignFlipTest().compute(
        [float(value) for value in range(1, 12)]
    )

    assert result.fold_count == 11
    assert result.permutation_count == 2048


def test_exact_paired_sign_flip_result_api_is_stable() -> None:
    result = ExactPairedSignFlipTest().compute(
        [1.0, 2.0]
    )

    assert tuple(vars(result)) == (
        "statistic",
        "p_value",
        "permutation_count",
        "fold_count",
    )
    assert 0.0 <= result.p_value <= 1.0


def test_exact_paired_sign_flip_rejects_empty_input() -> None:
    with pytest.raises(
        ValueError,
        match="differences cannot be empty",
    ):
        ExactPairedSignFlipTest().compute([])


@pytest.mark.parametrize(
    "invalid_value",
    [
        math.nan,
        math.inf,
        -math.inf,
    ],
)
def test_exact_paired_sign_flip_rejects_non_finite_input(
    invalid_value: float,
) -> None:
    with pytest.raises(
        ValueError,
        match="differences must contain only finite values",
    ):
        ExactPairedSignFlipTest().compute(
            [1.0, invalid_value]
        )


@pytest.mark.parametrize(
    "invalid_value",
    [
        True,
        "1.0",
        None,
    ],
)
def test_exact_paired_sign_flip_rejects_non_numeric_input(
    invalid_value: object,
) -> None:
    with pytest.raises(
        TypeError,
        match="differences must contain only real numbers",
    ):
        ExactPairedSignFlipTest().compute(
            [1.0, invalid_value]  # type: ignore[list-item]
        )


def test_exact_paired_sign_flip_rejects_infeasible_exact_input() -> None:
    with pytest.raises(
        ValueError,
        match="exact enumeration supports at most 20 differences",
    ):
        ExactPairedSignFlipTest().compute(
            [1.0] * 21
        )
