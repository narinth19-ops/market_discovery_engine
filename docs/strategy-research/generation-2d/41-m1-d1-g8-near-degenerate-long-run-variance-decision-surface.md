# Generation-2D M1 D1 G8 Near-Degenerate Long-Run Variance Decision Surface

## Status

DESIGN DECISION SURFACE - G8 DEGENERACY CONSTRUCTION UNRESOLVED

G8 is the mandatory synthetic-validation family for the near-degenerate
long-run-variance boundary.

The frozen D1 statistic semantics already require:

    M1_DEGENERATE_VARIANCE_BEHAVIOR = FAIL_CLOSED

and prohibit:

- epsilon floors;
- absolute-value substitution;
- variance repair;
- silently replacing non-positive HAC variance.

G8 therefore exists to verify this boundary behavior prospectively.

This document does not select a numerical degeneracy level.

It does not authorize synthetic execution.

## Scientific objective

G8 must test that D1:

1. remains numerically stable for small but valid positive long-run variance;
2. fails closed when the authoritative variance condition becomes invalid;
3. never repairs or regularizes an invalid variance estimate into an accepted
   statistic;
4. preserves deterministic behavior across repeated execution.

G8 is not a mechanism for making degenerate observations usable.

## Candidate construction classes

### D1 - Small common-scale process

    G8_FORM_D1_SMALL_COMMON_SCALE = CANDIDATE

Construct:

    X_t =
        s * Z_t

with:

    s > 0

and a fixed valid baseline process Z_t.

Strength:

- creates arbitrarily small variance deterministically.

Critical weakness:

- D1 is scale-equivariant;
- common positive scaling alone does not create a scientifically distinct
  studentized-statistic problem;
- therefore this is insufficient as the primary G8 construction.

### D2 - Near-cancellation serial process

    G8_FORM_D2_NEAR_CANCELLATION = PRIMARY_NEAR_DEGENERATE_CONSTRUCTION

Construct a prospectively frozen short-range dependent process whose
autocovariance structure produces a small positive long-run variance despite
non-trivial marginal variance.

Scientific value:

- directly stresses the HAC denominator;
- cannot be reduced to common scale normalization;
- exercises cancellation across autocovariances;
- remains compatible with the frozen weak-dependence envelope if parameters
  are kept strictly admissible.

### D3 - Exact zero long-run variance boundary case

    G8_FORM_D3_EXACT_ZERO_LONG_RUN_VARIANCE = REQUIRED_FAIL_CLOSED_CANDIDATE

This case exists only to verify:

    FAIL_CLOSED

It must never produce an accepted finite D1 statistic.

### D4 - Negative estimated HAC variance stress

    G8_FORM_D4_NEGATIVE_HAC_VARIANCE_STRESS = REQUIRED_FAIL_CLOSED_CANDIDATE

If the frozen finite-horizon HAC construction yields a non-positive variance
estimate for a preregistered stress path, the result must fail closed.

No epsilon repair is permitted.

### D5 - Result-dependent degeneracy search

    G8_FORM_D5_RESULT_DEPENDENT_SEARCH = PROHIBITED

The generator must not search synthetic outcomes for paths that happen to
produce unfavorable or favorable denominator behavior.

## Scientific ordering

Current scientific ordering:

    D2 = STRONGEST_PRIMARY_NEAR_DEGENERATE_CONSTRUCTION

    D3 = MANDATORY_EXACT_BOUNDARY_FAIL_CLOSED_CASE

    D4 = MANDATORY_NONPOSITIVE_ESTIMATE_FAIL_CLOSED_CASE

    D1 = INSUFFICIENT_AS_PRIMARY_DUE_TO_SCALE_EQUIVARIANCE

    D5 = PROHIBITED

No G8 construction is selected by this document.

## Candidate D2 process families

### C1 - MA(1) near cancellation

    G8_D2_C1_MA1_NEAR_CANCELLATION = PRIMARY_PROCESS_FAMILY

Let:

    X_t =
        epsilon_t + theta * epsilon_(t-1)

For unit-variance innovations:

    long_run_variance =
        (Decimal("1") + theta)^2

Thus:

    theta -> Decimal("-1")

creates small positive long-run variance while marginal variance remains:

    Decimal("1") + theta^2

strictly positive.

Strengths:

- exact analytical long-run variance;
- one explicit degeneracy parameter;
- finite-order dependence;
- deterministic boundary interpretation;
- no market fitting.

### C2 - AR(1) negative-dependence construction

    G8_D2_C2_NEGATIVE_AR1 = SECONDARY_CANDIDATE

Can reduce long-run variance under negative serial dependence.

Weakness:

- long-run variance approaches zero only near the stationarity boundary;
- introduces stronger coupling to AR initialization and persistence authority.

### C3 - Generic linear cancellation process

    G8_D2_C3_GENERIC_LINEAR = DEFERRED

Scientifically admissible but unnecessarily broad.

## Preliminary D2 ordering

    C1 = STRONGEST_PRIMARY_CANDIDATE

    C2 = SECONDARY_CANDIDATE

    C3 = DEFERRED

No D2 process family is selected.

## Degeneracy-level architecture

The eventual G8 primary design should contain:

    G8_L1_SMALL_POSITIVE_LRV = REQUIRED

    G8_L2_VERY_SMALL_POSITIVE_LRV = REQUIRED

    G8_L3_EXACT_ZERO_LRV = Decimal("0")

The numerical positive-LRV levels remain unresolved.

No level may be selected after observing validation outcomes.

## Fail-closed contract

For every G8 cell:

    NONFINITE_INPUT =
        FAIL_CLOSED

    NONPOSITIVE_HAC_VARIANCE =
        FAIL_CLOSED

    NONFINITE_STANDARD_ERROR =
        FAIL_CLOSED

    NONFINITE_STUDENTIZED_STATISTIC =
        FAIL_CLOSED

    EPSILON_VARIANCE_FLOOR =
        PROHIBITED

    ABSOLUTE_VALUE_VARIANCE_REPAIR =
        PROHIBITED

    SIGN_FLIP_VARIANCE_REPAIR =
        PROHIBITED

    RESULT_DEPENDENT_CELL_REMOVAL =
        PROHIBITED

## Current disposition

    G8_GENERATOR_FORM = D2_NEAR_CANCELLATION

    G8_FORM_D1_SMALL_COMMON_SCALE =
        INSUFFICIENT_AS_PRIMARY_DUE_TO_SCALE_EQUIVARIANCE

    G8_FORM_D2_NEAR_CANCELLATION = PRIMARY_NEAR_DEGENERATE_CONSTRUCTION

    G8_FORM_D3_EXACT_ZERO_LONG_RUN_VARIANCE =
        REQUIRED_FAIL_CLOSED_CANDIDATE

    G8_FORM_D4_NEGATIVE_HAC_VARIANCE_STRESS =
        REQUIRED_FAIL_CLOSED_CANDIDATE

    G8_FORM_D5_RESULT_DEPENDENT_SEARCH = PROHIBITED

    G8_D2_PROCESS_FAMILY = C1_MA1_NEAR_CANCELLATION

    G8_D2_C1_MA1_NEAR_CANCELLATION = PRIMARY_PROCESS_FAMILY

    G8_D2_C2_NEGATIVE_AR1 = SECONDARY_CANDIDATE

    G8_D2_C3_GENERIC_LINEAR = DEFERRED

    G8_D2_INNOVATION_DISTRIBUTION =
        STANDARD_GAUSSIAN

    G8_D2_INNOVATION_VARIANCE =
        Decimal("1")

    G8_D2_PROCESS_IDENTITY =
        X_t = epsilon_t + theta * epsilon_(t-1)

    G8_D2_MARGINAL_VARIANCE_IDENTITY =
        Decimal("1") + theta^2

    G8_D2_LAG1_COVARIANCE_IDENTITY =
        theta

    G8_D2_LONG_RUN_VARIANCE_IDENTITY =
        (Decimal("1") + theta)^2

    G8_D2_EXACT_ZERO_LRV_THETA =
        Decimal("-1")

    G8_D2_INVERTIBILITY_REQUIREMENT =
        NOT_REQUIRED_FOR_SYNTHETIC_VALIDATION_GENERATION

    G8_D2_THETA_L1 = Decimal("-0.80")

    G8_D2_THETA_L2 = Decimal("-0.90")

    G8_L1_SMALL_POSITIVE_LRV = Decimal("0.04")

    G8_L2_VERY_SMALL_POSITIVE_LRV = Decimal("0.01")

    G8_L3_EXACT_ZERO_LRV = Decimal("0")

    G8_D2_THETA_L3 =
        Decimal("-1")

    G8_LRV_TO_THETA_DERIVATION =
        theta = Decimal("-1") + sqrt(LRV)

    G8_L1_MARGINAL_VARIANCE =
        Decimal("1.64")

    G8_L2_MARGINAL_VARIANCE =
        Decimal("1.81")

    G8_L3_MARGINAL_VARIANCE =
        Decimal("2")

    G8_L1_ZERO_LRV_THETA_DISTANCE =
        Decimal("0.20")

    G8_L2_ZERO_LRV_THETA_DISTANCE =
        Decimal("0.10")

    G8_L3_DISPOSITION =
        REQUIRED_FAIL_CLOSED

    G8_LEVEL_AUTHORITY =
        DETERMINISTIC_FROM_FROZEN_LRV_TARGETS

    G8_FAIL_CLOSED_BEHAVIOR =
        REQUIRED

    D1_SYNTHETIC_PARAMETER_GRID = UNRESOLVED

    D1_SYNTHETIC_GRID_CARDINALITY = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    M1_CONFIDENCE_LEVEL = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No numerical G8 degeneracy level is selected.

No simulation is authorized.
