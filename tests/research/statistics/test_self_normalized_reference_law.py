from __future__ import annotations

from dataclasses import FrozenInstanceError, replace
import inspect
import math
from pathlib import Path

import pytest

import src.research.statistics.self_normalized_reference_law as reference_law
from src.research.statistics.self_normalized_reference_law import (
    REFERENCE_LAW_VERSION,
    CertifiedCriticalValueInterval,
    CertifiedEndpointRemainderBound,
    CertifiedTailInterval,
    PrecisionPolicy,
    ReferenceLawCertificationError,
    certified_endpoint_remainder_bound,
    certified_upper_critical_value,
    certified_upper_tail,
)
from src.research.statistics.validated_numerics_backend import (
    ValidatedNumericsBackendError,
    inspect_validated_numerics_backend,
)


U_MIN = 0.05 / 374
REQUIRED_LEVELS = (0.05, 0.01, 0.005, 0.001, U_MIN)
GRID = (
    -18.0,
    -16.0,
    -8.0,
    -4.0,
    -2.0,
    -1.0,
    -0.5,
    0.0,
    0.5,
    1.0,
    2.0,
    4.0,
    8.0,
    16.0,
    18.0,
)


@pytest.fixture(scope="module")
def precision_policy() -> PrecisionPolicy:
    return PrecisionPolicy(
        initial_bits=128,
        growth_factor=2,
        maximum_bits=1024,
    )


def _tail(
    statistic: float,
    precision_policy: PrecisionPolicy,
    tolerance: float = 1e-8,
) -> CertifiedTailInterval:
    return certified_upper_tail(
        statistic,
        absolute_tolerance=tolerance,
        precision_policy=precision_policy,
    )


def test_precision_policy_is_explicit_and_frozen(
    precision_policy: PrecisionPolicy,
) -> None:
    with pytest.raises(FrozenInstanceError):
        precision_policy.maximum_bits = 2048  # type: ignore[misc]


@pytest.mark.parametrize(
    ("initial_bits", "growth_factor", "maximum_bits"),
    [
        (0, 2, 128),
        (64, 1, 128),
        (128, 2, 64),
        (64.0, 2, 128),
    ],
)
def test_precision_policy_rejects_invalid_schedule(
    initial_bits: object,
    growth_factor: object,
    maximum_bits: object,
) -> None:
    with pytest.raises((TypeError, ValueError)):
        PrecisionPolicy(
            initial_bits=initial_bits,  # type: ignore[arg-type]
            growth_factor=growth_factor,  # type: ignore[arg-type]
            maximum_bits=maximum_bits,  # type: ignore[arg-type]
        )


def test_zero_tail_is_exact(
    precision_policy: PrecisionPolicy,
) -> None:
    result = _tail(0.0, precision_policy)

    assert isinstance(result, CertifiedTailInterval)
    assert result.statistic == 0.0
    assert result.lower_probability == 0.5
    assert result.upper_probability == 0.5
    assert result.interval_width == 0


def test_certified_tail_carrier_is_frozen(
    precision_policy: PrecisionPolicy,
) -> None:
    result = _tail(0.0, precision_policy)

    with pytest.raises(FrozenInstanceError):
        result.upper_probability = 0.6  # type: ignore[misc]


def test_negative_statistic_uses_exact_interval_symmetry(
    precision_policy: PrecisionPolicy,
) -> None:
    positive = _tail(4.0, precision_policy)
    negative = _tail(-4.0, precision_policy)

    assert negative.lower_probability == 1 - positive.upper_probability
    assert negative.upper_probability == 1 - positive.lower_probability


@pytest.mark.parametrize("statistic", GRID)
def test_probability_interval_invariants(
    statistic: float,
    precision_policy: PrecisionPolicy,
) -> None:
    result = _tail(statistic, precision_policy)

    assert math.isfinite(float(result.lower_probability))
    assert math.isfinite(float(result.upper_probability))
    assert 0 <= result.lower_probability
    assert result.lower_probability <= result.upper_probability
    assert result.upper_probability <= 1
    assert result.interval_width <= result.requested_absolute_tolerance
    assert result.reference_law_version == REFERENCE_LAW_VERSION


def test_survival_intervals_are_certification_compatible_monotone(
    precision_policy: PrecisionPolicy,
) -> None:
    results = [_tail(x, precision_policy) for x in GRID]

    for left, right in zip(results, results[1:]):
        assert left.upper_probability >= right.lower_probability


def test_separated_survival_intervals_are_strictly_ordered(
    precision_policy: PrecisionPolicy,
) -> None:
    results = [_tail(x, precision_policy) for x in (0.5, 2.0, 8.0, 18.0)]

    for left, right in zip(results, results[1:]):
        assert left.lower_probability > right.upper_probability


@pytest.mark.parametrize(
    ("statistic", "coarse_lower", "coarse_upper"),
    [
        (0.5, 0.40, 0.45),
        (2.0, 0.20, 0.27),
        (8.0, 0.01, 0.02),
        (16.0, 0.0002, 0.00032),
        (18.0, 0.00007, 0.00013),
    ],
)
def test_certified_tail_is_compatible_with_coarse_development_range(
    statistic: float,
    coarse_lower: float,
    coarse_upper: float,
    precision_policy: PrecisionPolicy,
) -> None:
    result = _tail(statistic, precision_policy)

    assert result.upper_probability >= coarse_lower
    assert result.lower_probability <= coarse_upper


def test_smallest_holm_level_keeps_frozen_width(
    precision_policy: PrecisionPolicy,
) -> None:
    required_width = min(1e-8, 0.005 * U_MIN)
    result = _tail(17.0, precision_policy, required_width)

    assert required_width == 1e-8
    assert result.interval_width <= required_width


def test_endpoint_remainder_is_positive_and_certified(
    precision_policy: PrecisionPolicy,
) -> None:
    result = certified_endpoint_remainder_bound(
        4.0,
        delta=0.05,
        precision_policy=precision_policy,
    )

    assert isinstance(result, CertifiedEndpointRemainderBound)
    assert result.lower_integral == 0
    assert result.upper_integral > 0
    assert result.delta == 0.05
    assert result.reference_law_version == REFERENCE_LAW_VERSION


def test_endpoint_remainder_shrinks_with_delta(
    precision_policy: PrecisionPolicy,
) -> None:
    coarse = certified_endpoint_remainder_bound(
        4.0,
        delta=0.05,
        precision_policy=precision_policy,
    )
    refined = certified_endpoint_remainder_bound(
        4.0,
        delta=0.025,
        precision_policy=precision_policy,
    )

    assert refined.upper_integral < coarse.upper_integral


def test_endpoint_remainder_replays_deterministically(
    precision_policy: PrecisionPolicy,
) -> None:
    first = certified_endpoint_remainder_bound(
        16.0,
        delta=0.01,
        precision_policy=precision_policy,
    )
    repeated = certified_endpoint_remainder_bound(
        16.0,
        delta=0.01,
        precision_policy=precision_policy,
    )

    assert first == repeated


def test_analytic_integration_failure_fails_closed(
    monkeypatch: pytest.MonkeyPatch,
    precision_policy: PrecisionPolicy,
) -> None:
    def fail_certification(*args: object, **kwargs: object) -> object:
        raise ArithmeticError("analytic ball not certified")

    monkeypatch.setattr(
        reference_law,
        "_validated_proper_interval_integral",
        fail_certification,
    )

    with pytest.raises(
        ReferenceLawCertificationError,
        match="validated integration failed",
    ):
        _tail(2.0, precision_policy)


def test_backend_gate_failure_fails_closed(
    monkeypatch: pytest.MonkeyPatch,
    precision_policy: PrecisionPolicy,
) -> None:
    def fail_backend() -> object:
        raise ValidatedNumericsBackendError("backend rejected")

    monkeypatch.setattr(
        reference_law,
        "inspect_validated_numerics_backend",
        fail_backend,
    )

    with pytest.raises(ReferenceLawCertificationError):
        _tail(2.0, precision_policy)


def test_tighter_tolerance_is_not_wider(
    precision_policy: PrecisionPolicy,
) -> None:
    coarse = _tail(16.0, precision_policy, 1e-8)
    tighter = _tail(16.0, precision_policy, 1e-10)

    assert tighter.interval_width <= coarse.interval_width
    assert tighter.precision_bits >= coarse.precision_bits


def test_precision_refines_when_initial_bits_are_insufficient() -> None:
    policy = PrecisionPolicy(
        initial_bits=32,
        growth_factor=2,
        maximum_bits=512,
    )
    result = _tail(16.0, policy, 1e-12)

    assert result.precision_bits > policy.initial_bits


def test_maximum_precision_exhaustion_fails_closed() -> None:
    policy = PrecisionPolicy(
        initial_bits=32,
        growth_factor=2,
        maximum_bits=32,
    )

    with pytest.raises(
        ReferenceLawCertificationError,
        match="maximum precision",
    ):
        _tail(16.0, policy, 1e-30)


def test_certified_tail_replays_identical_scientific_facts(
    precision_policy: PrecisionPolicy,
) -> None:
    assert _tail(8.0, precision_policy) == _tail(8.0, precision_policy)


@pytest.mark.parametrize("tail_probability", REQUIRED_LEVELS)
def test_required_critical_values_have_certified_crossing(
    tail_probability: float,
    precision_policy: PrecisionPolicy,
) -> None:
    result = certified_upper_critical_value(
        tail_probability,
        probability_tolerance=1e-8,
        precision_policy=precision_policy,
    )

    assert isinstance(result, CertifiedCriticalValueInterval)
    assert result.lower_critical_value < result.upper_critical_value
    assert result.lower_endpoint_tail.lower_probability >= tail_probability
    assert result.upper_endpoint_tail.upper_probability <= tail_probability
    assert result.backend_identity == result.lower_endpoint_tail.backend_identity
    assert result.backend_identity == result.upper_endpoint_tail.backend_identity


def test_critical_values_are_interval_safe_ordered(
    precision_policy: PrecisionPolicy,
) -> None:
    results = [
        certified_upper_critical_value(
            level,
            probability_tolerance=1e-8,
            precision_policy=precision_policy,
        )
        for level in REQUIRED_LEVELS
    ]

    for larger_tail, smaller_tail in zip(results, results[1:]):
        assert (
            larger_tail.upper_critical_value
            < smaller_tail.lower_critical_value
        )


def test_smallest_holm_critical_value_uses_deterministic_extreme_bracket(
    precision_policy: PrecisionPolicy,
) -> None:
    result = certified_upper_critical_value(
        U_MIN,
        probability_tolerance=1e-8,
        precision_policy=precision_policy,
    )

    assert result.search_bracket_lower <= 16
    assert result.search_bracket_upper >= 18
    assert result.bracket_expansion_count >= 0


@pytest.mark.parametrize("statistic", [math.nan, math.inf, -math.inf])
def test_tail_rejects_non_finite_statistic(
    statistic: float,
    precision_policy: PrecisionPolicy,
) -> None:
    with pytest.raises(ValueError, match="statistic must be finite"):
        _tail(statistic, precision_policy)


@pytest.mark.parametrize("tolerance", [0.0, -1e-8, math.nan, math.inf])
def test_tail_rejects_invalid_tolerance(
    tolerance: float,
    precision_policy: PrecisionPolicy,
) -> None:
    with pytest.raises(
        ValueError,
        match="absolute_tolerance must be finite and positive",
    ):
        _tail(1.0, precision_policy, tolerance)


@pytest.mark.parametrize("tail_probability", [0.0, -0.1, 0.5, 1.0, math.nan])
def test_positive_critical_value_rejects_invalid_probability(
    tail_probability: float,
    precision_policy: PrecisionPolicy,
) -> None:
    with pytest.raises(
        ValueError,
        match="tail_probability must be finite and between 0 and 0.5",
    ):
        certified_upper_critical_value(
            tail_probability,
            probability_tolerance=1e-8,
            precision_policy=precision_policy,
        )


def test_result_binds_authorized_backend_identity(
    precision_policy: PrecisionPolicy,
) -> None:
    result = _tail(2.0, precision_policy)

    assert result.backend_identity == inspect_validated_numerics_backend()


def test_result_rejects_unrelated_backend_claim(
    precision_policy: PrecisionPolicy,
) -> None:
    result = _tail(0.0, precision_policy)
    unrelated = replace(
        result.backend_identity,
        backend_name="unrelated-backend",
    )

    with pytest.raises(ValueError, match="authorized backend identity"):
        replace(result, backend_identity=unrelated)


def test_reference_law_version_is_bound_to_result(
    precision_policy: PrecisionPolicy,
) -> None:
    result = _tail(0.0, precision_policy)

    with pytest.raises(ValueError, match="reference law version"):
        replace(result, reference_law_version="different-law")


def test_public_evaluator_accepts_only_universal_mathematical_inputs() -> None:
    signature = inspect.signature(certified_upper_tail)

    assert tuple(signature.parameters) == (
        "statistic",
        "absolute_tolerance",
        "precision_policy",
    )
    prohibited = {
        "candidate_identity",
        "future_input_identity",
        "candidate_outcomes",
        "design_identity",
        "confirmation_result_identity",
    }
    assert prohibited.isdisjoint(signature.parameters)


def test_authoritative_module_has_no_scipy_or_float_quadrature_fallback() -> None:
    source = Path(reference_law.__file__).read_text()

    assert "scipy" not in source
    assert "quad(" not in source
    assert "simpson" not in source.lower()
