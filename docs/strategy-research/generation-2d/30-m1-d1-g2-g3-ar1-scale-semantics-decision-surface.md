# Generation-2D M1 D1 G2/G3 AR(1) Scale-Semantics Decision Surface

## Status

DESIGN DECISION SURFACE - AR(1) SCALE SEMANTICS UNRESOLVED

The primary G2/G3 generator form is:

    A1_GAUSSIAN_AR1

The primary initialization is:

    I1_EXACT_STATIONARY

This document defines the admissible scale-normalization semantics.

It does not select rho.

It does not select a numerical scale.

It does not authorize synthetic execution.

## Scientific issue

For the stationary AR(1) process:

    X_t = rho * X_(t-1) + epsilon_t

the innovation variance and stationary marginal variance are linked by:

    Var(X_t) = Var(epsilon_t) / (1 - rho^2)

Therefore holding innovation variance fixed causes the stationary marginal
variance to change with rho.

Holding stationary marginal variance fixed instead requires the innovation
variance to vary deterministically with rho.

This choice affects comparability across G2/G3 dependence-strength cells.

## Candidate semantics

### S1 - Fixed innovation scale

    AR1_SCALE_S1_FIXED_INNOVATION = SECONDARY_SCALE_SENSITIVITY

The innovation variance is held fixed across rho.

Strength:

- simple generator semantics.

Weakness:

- stationary marginal variance changes with rho;
- dependence strength and marginal scale change simultaneously;
- this confounds the intended dependence-only comparison.

### S2 - Fixed stationary marginal variance

    AR1_SCALE_S2_FIXED_STATIONARY_MARGINAL_VARIANCE = PRIMARY_SCALE_SEMANTICS

The stationary marginal variance is held constant across rho.

Innovation variance is then determined prospectively by:

    innovation_variance =
        stationary_variance * (1 - rho^2)

Strengths:

- isolates the dependence dimension more cleanly;
- positive and negative rho with equal absolute magnitude have equal marginal
  variance;
- directly supports dependence-strength coverage comparison.

Requirement:

The target stationary variance must be frozen independently of outcomes.

### S3 - Unit long-run variance normalization

    AR1_SCALE_S3_FIXED_LONG_RUN_VARIANCE = SECONDARY_INFERENCE_DIAGNOSTIC

Scale is adjusted so the long-run variance is fixed across rho.

Strength:

- directly relevant to mean inference.

Weakness:

- changes short-horizon marginal scale materially with rho;
- adds a stronger coupling between generator scale and the inferential object.

### S4 - Market-fitted scale

    AR1_SCALE_S4_MARKET_FITTED = PROHIBITED

Generation-2C or future P3 market evidence must not select the synthetic scale.

### S5 - Result-dependent scale selection

    AR1_SCALE_S5_RESULT_DEPENDENT = PROHIBITED

Scale semantics must not change after observing validation results.

## Scientific ordering

Current scientific ordering:

    S2 = STRONGEST_PRIMARY_CANDIDATE

    S1 = SECONDARY_SCALE_SENSITIVITY

    S3 = SECONDARY_INFERENCE_NORMALIZATION_CANDIDATE

    S4 = PROHIBITED

    S5 = PROHIBITED

Reason:

The primary G2/G3 scientific dimension is dependence strength.

Holding the stationary marginal variance fixed avoids changing both dependence
and marginal scale at the same time.

No scale semantics are selected by this document.

## Current disposition

    G2_G3_AR1_SCALE_SEMANTICS = S2_FIXED_STATIONARY_MARGINAL_VARIANCE

    AR1_SCALE_S1_FIXED_INNOVATION = SECONDARY_SCALE_SENSITIVITY

    AR1_SCALE_S2_FIXED_STATIONARY_MARGINAL_VARIANCE = PRIMARY_SCALE_SEMANTICS

    AR1_SCALE_S3_FIXED_LONG_RUN_VARIANCE = SECONDARY_INFERENCE_DIAGNOSTIC

    AR1_SCALE_S4_MARKET_FITTED = PROHIBITED

    AR1_SCALE_S5_RESULT_DEPENDENT = PROHIBITED

    G2_G3_AR1_STATIONARY_VARIANCE = UNRESOLVED

    G2_G3_AR1_INNOVATION_SCALE = DERIVED_FROM_UNIT_STATIONARY_VARIANCE_AND_RHO

    G2_G3_AR1_INNOVATION_VARIANCE_RULE =
        Decimal("1") - rho^2

    G2_G3_AR1_INNOVATION_STANDARD_DEVIATION_RULE =
        sqrt(Decimal("1") - rho^2)

    G2_G3_AR1_INNOVATION_SCALE_AUTHORITY =
        DETERMINISTIC_DERIVED_QUANTITY

    G2_AR1_COEFFICIENT_VALUES = UNRESOLVED

    G3_AR1_COEFFICIENT_VALUES = UNRESOLVED

    D1_SYNTHETIC_GRID_CARDINALITY = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED
