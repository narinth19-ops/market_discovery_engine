# D37 Phase 0.2B-1 — certified reference-law RED contract

Status: **RED COMPLETE; GREEN NOT IMPLEMENTED**

## Public contract

The production boundary is specified as:

```text
PrecisionPolicy(
    initial_bits,
    growth_factor,
    maximum_bits,
)

certified_upper_tail(
    statistic,
    *,
    absolute_tolerance,
    precision_policy,
) -> CertifiedTailInterval

certified_endpoint_remainder_bound(
    statistic,
    *,
    delta,
    precision_policy,
) -> CertifiedEndpointRemainderBound

certified_upper_critical_value(
    tail_probability,
    *,
    probability_tolerance,
    precision_policy,
) -> CertifiedCriticalValueInterval
```

No precision schedule is silently selected. The caller must supply an
immutable, finite schedule; Phase 0.2B-2 must justify any eventual convenience
policy separately.

## Certified tail facts

`CertifiedTailInterval` retains the finite statistic, lower and upper
probability, requested tolerance, precision actually used, authorized backend
facts and narrow reference-law version. It is frozen and validates:

```text
0 <= lower_probability <= upper_probability <= 1
upper_probability - lower_probability <= requested_absolute_tolerance
```

The API never returns an authoritative bare float. At zero it returns exactly
`[0.5,0.5]`. For positive `x` enclosed by `[L,U]`, negative `-x` returns the
exact transformed interval `[1-U,1-L]`.

The deterministic grid covers both signs and the central/extreme regions from
`-18` through `18`. Development estimates are used only as deliberately broad
compatibility ranges, never exact expected values.

## Numerical certification

For `x>0`, the endpoint helper certifies

```text
0 <= integral_0^delta f_x(theta) dtheta
  <= delta * f_x(delta).
```

The bound must be positive, deterministic and shrink as `delta` decreases.
The proper interval must use the authorized `python-flint`/Arb validated
integration path. Analytic-callback failure, backend-gate failure, non-finite
balls, insufficient precision or resource exhaustion fail closed. SciPy,
ordinary float quadrature and heuristic convergence cannot be authoritative.

Precision grows by the explicit policy. Tighter tolerance cannot yield a wider
interval; repeated calls return identical scientific facts; reaching maximum
precision without certification raises `ReferenceLawCertificationError`.

At each requested D37 tail the final probability width is bounded by

```text
min(1e-8, 0.005 * requested_tail_level).
```

At `0.05/374` this is exactly `1e-8`.

## Certified inversion

The inversion contract covers `0.05`, `0.01`, `0.005`, `0.001` and
`0.05/374`. Its immutable carrier encloses the critical point and retains
certified tail intervals at both bracket endpoints. Those intervals must prove

```text
S(lower_critical_value) >= u
S(upper_critical_value) <= u.
```

Critical intervals are strictly ordered when the target levels are separable.
The smallest Holm level starts from the outcome-independent coarse `[16,18]`
development bracket and expands deterministically if certification requires;
the bracket is not treated as authoritative truth.

## Identity and universality

Every carrier binds the already-authorized backend facts and reference-law
version. Version/capability mismatch and unrelated backend claims are rejected.
Full result hashing and cross-platform serialization remain D07-owned.

The public evaluator accepts only statistic, tolerance and numerical policy.
It accepts no candidate, future-input, outcome, D37-design or confirmation
identity. The reference law remains universal and candidate-independent.

## Failure semantics

Reject non-finite statistics, invalid tolerances, invalid precision policies,
tail probabilities outside the positive-critical domain `(0,0.5)`, backend
failure, analytic-certification failure and maximum-precision exhaustion.
There is no heuristic or SciPy fallback.

## RED evidence

Focused command:

```text
.venv/bin/pytest -p no:cacheprovider \
  tests/research/statistics/test_self_normalized_reference_law.py -v
```

Expected and observed RED state before production implementation:

```text
ModuleNotFoundError:
No module named 'src.research.statistics.self_normalized_reference_law'
```

No reference-law production module, D37 calibration or future-data access is
part of this milestone.
