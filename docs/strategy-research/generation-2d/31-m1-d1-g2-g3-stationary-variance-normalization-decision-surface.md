# Generation-2D M1 D1 G2/G3 Stationary-Variance Normalization Decision Surface

## Status

DESIGN DECISION SURFACE - STATIONARY VARIANCE NORMALIZATION UNRESOLVED

The primary AR(1) scale semantics are frozen as:

    S2_FIXED_STATIONARY_MARGINAL_VARIANCE

This document defines admissible normalization architectures for that stationary
marginal variance.

It does not select rho.

It does not authorize synthetic execution.

## Scientific objective

The normalization should isolate dependence strength while avoiding unnecessary
scale degrees of freedom.

Because the D1 validation target is coverage behavior rather than realistic
market volatility magnitude, the primary normalization should be dimensionless,
deterministic, and outcome-independent.

## Candidate normalizations

### N1 - Unit stationary variance

    AR1_VARIANCE_N1_UNIT_STATIONARY_VARIANCE = PRIMARY_CANONICAL_NORMALIZATION

Define:

    stationary_variance = 1

Then for each admissible rho:

    innovation_variance = 1 - rho^2

Strengths:

- dimensionless;
- simplest cross-rho comparison;
- equal stationary marginal variance across positive and negative rho;
- introduces no arbitrary market scale;
- deterministic once rho is frozen.

### N2 - Arbitrary fixed positive stationary variance

    AR1_VARIANCE_N2_FIXED_POSITIVE_VARIANCE = SCIENTIFICALLY_EQUIVALENT_BY_SCALE_EQUIVARIANCE

A prospectively frozen positive constant is used for every rho.

Scientific property:

Any positive constant differs from N1 only by common scale for scale-equivariant
statistics.

Requirement:

The value must have independent authority and must not be market fitted.

### N3 - Multiple stationary-variance sensitivity levels

    AR1_VARIANCE_N3_MULTI_SCALE_SENSITIVITY = SECONDARY_SCALE_SENSITIVITY

Several prospectively frozen positive variances may be used as a numerical or
scale-equivariance sensitivity diagnostic.

This must not create multiple primary validation claims unless separately
authorized.

### N4 - Market-fitted stationary variance

    AR1_VARIANCE_N4_MARKET_FITTED = PROHIBITED

Generation-2C or future P3 observations must not determine the synthetic
stationary variance.

### N5 - Result-dependent normalization

    AR1_VARIANCE_N5_RESULT_DEPENDENT = PROHIBITED

The normalization must not change after observing coverage or critical-value
results.

## Scale-equivariance requirement

Before N1 is finally frozen, the later statistical-construction contract must
state whether the D1 statistic and one-sided bound are invariant or equivariant
under common positive rescaling.

If exact scale-equivariance holds, unit stationary variance is the canonical
normalization and no scientific information is lost.

If scale-equivariance does not hold, that failure must be resolved explicitly
before synthetic execution.

Therefore:

    D1_SCALE_EQUIVARIANCE_STATUS = PROVEN_BY_EXACT_CONSTRUCTION

## Scientific ordering

Current scientific ordering:

    N1 = STRONGEST_PRIMARY_CANDIDATE

    N2 = SCIENTIFICALLY_EQUIVALENT_IF_SCALE_EQUIVARIANT

    N3 = SECONDARY_SCALE_SENSITIVITY

    N4 = PROHIBITED

    N5 = PROHIBITED

No normalization is selected by this document.

## Current disposition

    G2_G3_AR1_STATIONARY_VARIANCE_NORMALIZATION = N1_UNIT_STATIONARY_VARIANCE

    AR1_VARIANCE_N1_UNIT_STATIONARY_VARIANCE = PRIMARY_CANONICAL_NORMALIZATION

    AR1_VARIANCE_N2_FIXED_POSITIVE_VARIANCE = SCIENTIFICALLY_EQUIVALENT_BY_SCALE_EQUIVARIANCE

    AR1_VARIANCE_N3_MULTI_SCALE_SENSITIVITY = SECONDARY_SCALE_SENSITIVITY

    AR1_VARIANCE_N4_MARKET_FITTED = PROHIBITED

    AR1_VARIANCE_N5_RESULT_DEPENDENT = PROHIBITED

    D1_SCALE_EQUIVARIANCE_STATUS = PROVEN_BY_EXACT_CONSTRUCTION

    G2_G3_AR1_STATIONARY_VARIANCE = Decimal("1")

    G2_G3_AR1_INNOVATION_SCALE = UNRESOLVED

    G2_AR1_COEFFICIENT_VALUES = UNRESOLVED

    G3_AR1_COEFFICIENT_VALUES = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED
