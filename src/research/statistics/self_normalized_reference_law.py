from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext
from fractions import Fraction
import math
from numbers import Real
import re

from flint import acb, arb, ctx

from .validated_numerics_backend import (
    CAPABILITY_CONTRACT_VERSION,
    REQUIRED_CAPABILITIES,
    REQUIRED_FLINT_VERSION,
    REQUIRED_PYTHON_FLINT_VERSION,
    ValidatedNumericsBackendError,
    ValidatedNumericsBackendFacts,
    inspect_validated_numerics_backend,
)


REFERENCE_LAW_VERSION = "ADR0005_D37_BROWNIAN_CRAIG_LAPLACE_V1"

_DECIMAL_ZERO = Decimal(0)
_DECIMAL_HALF = Decimal("0.5")
_DECIMAL_ONE = Decimal(1)
_BALL_PATTERN = re.compile(
    r"^\[(?P<mid>[^ ]+) \+/- (?P<rad>[^\]]+)\]$"
)


class ReferenceLawCertificationError(RuntimeError):
    """The Brownian reference-law calculation could not be certified."""


@dataclass(frozen=True)
class PrecisionPolicy:
    initial_bits: int
    growth_factor: int
    maximum_bits: int

    def __post_init__(self) -> None:
        for name, value in (
            ("initial_bits", self.initial_bits),
            ("growth_factor", self.growth_factor),
            ("maximum_bits", self.maximum_bits),
        ):
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"{name} must be an integer")
        if self.initial_bits <= 0:
            raise ValueError("initial_bits must be positive")
        if self.growth_factor <= 1:
            raise ValueError("growth_factor must be greater than one")
        if self.maximum_bits < self.initial_bits:
            raise ValueError(
                "maximum_bits must be at least initial_bits"
            )


def _is_authorized_backend(
    facts: ValidatedNumericsBackendFacts,
) -> bool:
    return (
        facts.backend_name == "python-flint"
        and facts.python_flint_version
        == REQUIRED_PYTHON_FLINT_VERSION
        and facts.flint_version == REQUIRED_FLINT_VERSION
        and facts.capability_contract_version
        == CAPABILITY_CONTRACT_VERSION
        and facts.capabilities == REQUIRED_CAPABILITIES
    )


def _validate_common_identity(
    *,
    backend_identity: ValidatedNumericsBackendFacts,
    reference_law_version: str,
) -> None:
    if not _is_authorized_backend(backend_identity):
        raise ValueError("authorized backend identity is required")
    if reference_law_version != REFERENCE_LAW_VERSION:
        raise ValueError("reference law version is not authorized")


@dataclass(frozen=True)
class CertifiedTailInterval:
    statistic: float
    lower_probability: Decimal
    upper_probability: Decimal
    requested_absolute_tolerance: float
    precision_bits: int
    backend_identity: ValidatedNumericsBackendFacts
    reference_law_version: str

    def __post_init__(self) -> None:
        if not math.isfinite(self.statistic):
            raise ValueError("statistic must be finite")
        if (
            not _DECIMAL_ZERO <= self.lower_probability
            <= self.upper_probability <= _DECIMAL_ONE
        ):
            raise ValueError(
                "certified probability bounds must be ordered in [0,1]"
            )
        if (
            not math.isfinite(self.requested_absolute_tolerance)
            or self.requested_absolute_tolerance <= 0
        ):
            raise ValueError(
                "absolute_tolerance must be finite and positive"
            )
        if self.interval_width > Decimal.from_float(
            self.requested_absolute_tolerance
        ):
            raise ValueError(
                "certified probability interval exceeds requested tolerance"
            )
        if (
            isinstance(self.precision_bits, bool)
            or not isinstance(self.precision_bits, int)
            or self.precision_bits < 0
        ):
            raise ValueError("precision_bits must be a nonnegative integer")
        _validate_common_identity(
            backend_identity=self.backend_identity,
            reference_law_version=self.reference_law_version,
        )

    @property
    def interval_width(self) -> Decimal:
        return self.upper_probability - self.lower_probability


@dataclass(frozen=True)
class CertifiedEndpointRemainderBound:
    statistic: float
    delta: float
    lower_integral: Decimal
    upper_integral: Decimal
    precision_bits: int
    backend_identity: ValidatedNumericsBackendFacts
    reference_law_version: str

    def __post_init__(self) -> None:
        if not math.isfinite(self.statistic) or self.statistic <= 0:
            raise ValueError("statistic must be finite and positive")
        if (
            not math.isfinite(self.delta)
            or not 0 < self.delta < math.pi / 2
        ):
            raise ValueError("delta must be finite and between 0 and pi/2")
        if not (
            self.lower_integral == _DECIMAL_ZERO
            and self.upper_integral > _DECIMAL_ZERO
        ):
            raise ValueError("endpoint integral bound must be [0,U], U>0")
        if (
            isinstance(self.precision_bits, bool)
            or not isinstance(self.precision_bits, int)
            or self.precision_bits <= 0
        ):
            raise ValueError("precision_bits must be positive")
        _validate_common_identity(
            backend_identity=self.backend_identity,
            reference_law_version=self.reference_law_version,
        )


@dataclass(frozen=True)
class CertifiedCriticalValueInterval:
    tail_probability: float
    lower_critical_value: float
    upper_critical_value: float
    probability_tolerance: float
    lower_endpoint_tail: CertifiedTailInterval
    upper_endpoint_tail: CertifiedTailInterval
    search_bracket_lower: float
    search_bracket_upper: float
    bracket_expansion_count: int
    backend_identity: ValidatedNumericsBackendFacts
    reference_law_version: str

    def __post_init__(self) -> None:
        if (
            not math.isfinite(self.tail_probability)
            or not 0 < self.tail_probability < 0.5
        ):
            raise ValueError(
                "tail_probability must be finite and between 0 and 0.5"
            )
        if not (
            math.isfinite(self.lower_critical_value)
            and math.isfinite(self.upper_critical_value)
            and self.lower_critical_value < self.upper_critical_value
        ):
            raise ValueError("critical value interval must be finite and ordered")
        if (
            not math.isfinite(self.probability_tolerance)
            or self.probability_tolerance <= 0
        ):
            raise ValueError(
                "probability_tolerance must be finite and positive"
            )
        target = Decimal.from_float(self.tail_probability)
        if self.lower_endpoint_tail.lower_probability < target:
            raise ValueError("lower critical endpoint does not certify crossing")
        if self.upper_endpoint_tail.upper_probability > target:
            raise ValueError("upper critical endpoint does not certify crossing")
        if (
            self.lower_endpoint_tail.backend_identity
            != self.backend_identity
            or self.upper_endpoint_tail.backend_identity
            != self.backend_identity
        ):
            raise ValueError("critical endpoint backend identities differ")
        if (
            self.lower_endpoint_tail.statistic
            != self.lower_critical_value
            or self.upper_endpoint_tail.statistic
            != self.upper_critical_value
        ):
            raise ValueError("critical endpoint statistics differ")
        if not (
            self.search_bracket_lower <= self.lower_critical_value
            and self.upper_critical_value <= self.search_bracket_upper
        ):
            raise ValueError("critical interval escaped search bracket")
        if (
            isinstance(self.bracket_expansion_count, bool)
            or not isinstance(self.bracket_expansion_count, int)
            or self.bracket_expansion_count < 0
        ):
            raise ValueError("bracket_expansion_count must be nonnegative")
        _validate_common_identity(
            backend_identity=self.backend_identity,
            reference_law_version=self.reference_law_version,
        )


def _validated_backend() -> ValidatedNumericsBackendFacts:
    try:
        facts = inspect_validated_numerics_backend()
    except ValidatedNumericsBackendError as exc:
        raise ReferenceLawCertificationError(
            "validated numerics backend gate failed"
        ) from exc
    if not _is_authorized_backend(facts):
        raise ReferenceLawCertificationError(
            "validated numerics backend identity is unauthorized"
        )
    return facts


def _finite_positive(value: object, *, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError(f"{name} must be a real number")
    converted = float(value)
    if not math.isfinite(converted) or converted <= 0:
        raise ValueError(f"{name} must be finite and positive")
    return converted


def _finite_statistic(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError("statistic must be a real number")
    converted = float(value)
    if not math.isfinite(converted):
        raise ValueError("statistic must be finite")
    return converted


def _indeterminate_complex_ball() -> acb:
    return acb(arb.nan(), arb.nan())


def _integrand(
    theta: acb,
    analytic: bool,
    *,
    statistic: arb,
) -> acb:
    sine = theta.sin()
    if analytic and sine.contains(0):
        return _indeterminate_complex_ball()
    scaled = statistic / sine
    denominator = scaled.sinh()
    if analytic and denominator.contains(0):
        return _indeterminate_complex_ball()
    ratio = scaled / denominator
    if analytic and not (ratio.real > 0):
        return _indeterminate_complex_ball()
    return ratio.sqrt()


def _validated_proper_interval_integral(
    *,
    statistic: arb,
    delta: arb,
) -> acb:
    return acb.integral(
        lambda theta, analytic: _integrand(
            theta,
            analytic,
            statistic=statistic,
        ),
        delta,
        arb.pi() / 2,
    )


def _endpoint_upper_ball(*, statistic: arb, delta: arb) -> arb:
    scaled = statistic / delta.sin()
    value = (scaled / scaled.sinh()).sqrt()
    return delta * value


def _decimal_digits(bits: int) -> int:
    return max(40, math.ceil(bits * math.log10(2)) + 20)


def _arb_decimal_bounds(value: arb, *, bits: int) -> tuple[Decimal, Decimal]:
    if not value.is_finite():
        raise ReferenceLawCertificationError(
            "validated arithmetic produced a non-finite ball"
        )
    digits = _decimal_digits(bits)
    text = value.str(digits, more=True)
    match = _BALL_PATTERN.match(text)
    with localcontext() as decimal_context:
        decimal_context.prec = digits + 20
        if match is None:
            exact = Decimal(text)
            return exact, exact
        midpoint = Decimal(match.group("mid"))
        radius = Decimal(match.group("rad"))
        decimal_context.rounding = ROUND_FLOOR
        lower = midpoint - radius
        decimal_context.rounding = ROUND_CEILING
        upper = midpoint + radius
    return lower, upper


def _endpoint_interval_ball(*, statistic: arb, delta: arb) -> arb:
    upper = _endpoint_upper_ball(statistic=statistic, delta=delta).abs_upper()
    half = upper / 2
    return arb(half, half)


def _deterministic_delta(statistic: float) -> Fraction:
    exact_statistic = Fraction.from_float(statistic)
    return min(Fraction(1, 100), exact_statistic / 64)


def _positive_tail_ball(
    statistic: float,
    *,
    bits: int,
) -> arb:
    exact_statistic = Fraction.from_float(statistic)
    delta_fraction = _deterministic_delta(statistic)
    statistic_ball = arb(
        f"{exact_statistic.numerator}/{exact_statistic.denominator}"
    )
    delta_ball = arb(
        f"{delta_fraction.numerator}/{delta_fraction.denominator}"
    )
    try:
        proper = _validated_proper_interval_integral(
            statistic=statistic_ball,
            delta=delta_ball,
        )
    except Exception as exc:
        raise ReferenceLawCertificationError(
            "validated integration failed"
        ) from exc
    if not proper.is_finite() or not proper.imag.contains(0):
        raise ReferenceLawCertificationError(
            "validated integration failed to certify a real finite result"
        )
    total = (
        proper.real
        + _endpoint_interval_ball(
            statistic=statistic_ball,
            delta=delta_ball,
        )
    ) / arb.pi()
    if not total.is_finite():
        raise ReferenceLawCertificationError(
            "validated integration produced a non-finite probability"
        )
    return total


def _next_precision(bits: int, policy: PrecisionPolicy) -> int | None:
    if bits >= policy.maximum_bits:
        return None
    return min(bits * policy.growth_factor, policy.maximum_bits)


def certified_endpoint_remainder_bound(
    statistic: float,
    *,
    delta: float,
    precision_policy: PrecisionPolicy,
) -> CertifiedEndpointRemainderBound:
    statistic_value = _finite_statistic(statistic)
    if statistic_value <= 0:
        raise ValueError("statistic must be finite and positive")
    delta_value = _finite_positive(delta, name="delta")
    if delta_value >= math.pi / 2:
        raise ValueError("delta must be finite and between 0 and pi/2")
    facts = _validated_backend()
    bits = precision_policy.initial_bits
    exact_statistic = Fraction.from_float(statistic_value)
    exact_delta = Fraction.from_float(delta_value)
    with ctx.workprec(bits):
        upper_ball = _endpoint_upper_ball(
            statistic=arb(
                f"{exact_statistic.numerator}/{exact_statistic.denominator}"
            ),
            delta=arb(f"{exact_delta.numerator}/{exact_delta.denominator}"),
        )
        _, upper = _arb_decimal_bounds(upper_ball, bits=bits)
    return CertifiedEndpointRemainderBound(
        statistic=statistic_value,
        delta=delta_value,
        lower_integral=_DECIMAL_ZERO,
        upper_integral=upper,
        precision_bits=bits,
        backend_identity=facts,
        reference_law_version=REFERENCE_LAW_VERSION,
    )


def certified_upper_tail(
    statistic: float,
    *,
    absolute_tolerance: float,
    precision_policy: PrecisionPolicy,
) -> CertifiedTailInterval:
    statistic_value = _finite_statistic(statistic)
    tolerance = _finite_positive(
        absolute_tolerance,
        name="absolute_tolerance",
    )
    if not isinstance(precision_policy, PrecisionPolicy):
        raise TypeError("precision_policy must be PrecisionPolicy")
    facts = _validated_backend()

    if statistic_value == 0:
        return CertifiedTailInterval(
            statistic=statistic_value,
            lower_probability=_DECIMAL_HALF,
            upper_probability=_DECIMAL_HALF,
            requested_absolute_tolerance=tolerance,
            precision_bits=0,
            backend_identity=facts,
            reference_law_version=REFERENCE_LAW_VERSION,
        )

    positive_statistic = abs(statistic_value)
    bits = precision_policy.initial_bits
    tolerance_decimal = Decimal.from_float(tolerance)
    while True:
        with ctx.workprec(bits):
            probability_ball = _positive_tail_ball(
                positive_statistic,
                bits=bits,
            )
            lower, upper = _arb_decimal_bounds(
                probability_ball,
                bits=bits,
            )
        lower = max(_DECIMAL_ZERO, lower)
        upper = min(_DECIMAL_ONE, upper)
        if statistic_value < 0:
            lower, upper = _DECIMAL_ONE - upper, _DECIMAL_ONE - lower
        if upper - lower <= tolerance_decimal:
            return CertifiedTailInterval(
                statistic=statistic_value,
                lower_probability=lower,
                upper_probability=upper,
                requested_absolute_tolerance=tolerance,
                precision_bits=bits,
                backend_identity=facts,
                reference_law_version=REFERENCE_LAW_VERSION,
            )
        next_bits = _next_precision(bits, precision_policy)
        if next_bits is None:
            raise ReferenceLawCertificationError(
                "maximum precision reached before certification"
            )
        bits = next_bits


def _tail_for_inversion(
    statistic: float,
    *,
    probability_tolerance: float,
    precision_policy: PrecisionPolicy,
) -> CertifiedTailInterval:
    return certified_upper_tail(
        statistic,
        absolute_tolerance=probability_tolerance / 16,
        precision_policy=precision_policy,
    )


def certified_upper_critical_value(
    tail_probability: float,
    *,
    probability_tolerance: float,
    precision_policy: PrecisionPolicy,
) -> CertifiedCriticalValueInterval:
    if (
        isinstance(tail_probability, bool)
        or not isinstance(tail_probability, Real)
    ):
        raise TypeError("tail_probability must be a real number")
    target = float(tail_probability)
    if not math.isfinite(target) or not 0 < target < 0.5:
        raise ValueError(
            "tail_probability must be finite and between 0 and 0.5"
        )
    tolerance = _finite_positive(
        probability_tolerance,
        name="probability_tolerance",
    )
    if not isinstance(precision_policy, PrecisionPolicy):
        raise TypeError("precision_policy must be PrecisionPolicy")
    facts = _validated_backend()
    target_decimal = Decimal.from_float(target)
    tolerance_decimal = Decimal.from_float(tolerance)

    search_lower = 0.0
    search_upper = 18.0
    expansion_count = 0
    lower_value = search_lower
    upper_value = search_upper
    lower_tail = _tail_for_inversion(
        lower_value,
        probability_tolerance=tolerance,
        precision_policy=precision_policy,
    )
    upper_tail = _tail_for_inversion(
        upper_value,
        probability_tolerance=tolerance,
        precision_policy=precision_policy,
    )
    while upper_tail.upper_probability > target_decimal:
        if expansion_count >= 16:
            raise ReferenceLawCertificationError(
                "critical-value bracket expansion exhausted"
            )
        upper_value *= 2
        search_upper = upper_value
        expansion_count += 1
        upper_tail = _tail_for_inversion(
            upper_value,
            probability_tolerance=tolerance,
            precision_policy=precision_policy,
        )

    for _ in range(256):
        left_gap = lower_tail.lower_probability - target_decimal
        right_gap = target_decimal - upper_tail.upper_probability
        if (
            left_gap >= 0
            and right_gap >= 0
            and left_gap <= tolerance_decimal
            and right_gap <= tolerance_decimal
        ):
            return CertifiedCriticalValueInterval(
                tail_probability=target,
                lower_critical_value=lower_value,
                upper_critical_value=upper_value,
                probability_tolerance=tolerance,
                lower_endpoint_tail=lower_tail,
                upper_endpoint_tail=upper_tail,
                search_bracket_lower=search_lower,
                search_bracket_upper=search_upper,
                bracket_expansion_count=expansion_count,
                backend_identity=facts,
                reference_law_version=REFERENCE_LAW_VERSION,
            )

        midpoint = (lower_value + upper_value) / 2
        if not lower_value < midpoint < upper_value:
            raise ReferenceLawCertificationError(
                "critical-value inversion exhausted floating-point bracket"
            )
        midpoint_tail = _tail_for_inversion(
            midpoint,
            probability_tolerance=tolerance,
            precision_policy=precision_policy,
        )
        if midpoint_tail.lower_probability >= target_decimal:
            lower_value = midpoint
            lower_tail = midpoint_tail
        elif midpoint_tail.upper_probability <= target_decimal:
            upper_value = midpoint
            upper_tail = midpoint_tail
        else:
            refined_tolerance = tolerance / 128
            midpoint_tail = certified_upper_tail(
                midpoint,
                absolute_tolerance=refined_tolerance,
                precision_policy=precision_policy,
            )
            if midpoint_tail.lower_probability >= target_decimal:
                lower_value = midpoint
                lower_tail = midpoint_tail
            elif midpoint_tail.upper_probability <= target_decimal:
                upper_value = midpoint
                upper_tail = midpoint_tail
            else:
                raise ReferenceLawCertificationError(
                    "critical-value crossing remained numerically ambiguous"
                )

    raise ReferenceLawCertificationError(
        "critical-value inversion iteration limit reached"
    )


__all__ = (
    "REFERENCE_LAW_VERSION",
    "CertifiedCriticalValueInterval",
    "CertifiedEndpointRemainderBound",
    "CertifiedTailInterval",
    "PrecisionPolicy",
    "ReferenceLawCertificationError",
    "certified_endpoint_remainder_bound",
    "certified_upper_critical_value",
    "certified_upper_tail",
)
