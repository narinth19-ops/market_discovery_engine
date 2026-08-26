# Generation-2D M1 Calibration Precision Decision Surface

## Status

DESIGN DECISION SURFACE - PRE-CALIBRATION PRECISION AUTHORITY

This document defines the unresolved precision decision required by the frozen
M1 capacity-exceedance-rate calibration method.

It does not select a numerical exceedance-rate target.

It does not select a numerical P3 risk-budget threshold.

It does not select minimum supported months.

It does not select minimum eligible exposure-minute support.

It does not select the calibration month count.

It does not authorize calibration execution.

It does not authorize Generation-2D evaluation.

## Governing calibration method

The frozen primary threshold-calibration method is:

    P3_THRESHOLD_CALIBRATION_METHOD =
        M1_FIXED_EXCEEDANCE_RATE_TARGET

The frozen primary metric is:

    P3_CALIBRATION_PRIMARY_METRIC =
        CAPACITY_EXCEEDANCE_RATE

The observation unit is:

    ONE_CANONICAL_EXPOSURE_MINUTE

The exceedance comparison is:

    STRICTLY_GREATER_THAN

## Precision question

Before numerical support requirements or calibration duration are selected,
Generation-2D must define how precisely the calibration population must
characterize the exceedance rate associated with a candidate P3 threshold.

The unresolved scientific question is:

    What uncertainty bound must be satisfied before a numerical P3 threshold
    may be considered sufficiently calibrated?

## Candidate precision architectures

### Q1 - Absolute confidence-width criterion

Require a prospectively frozen confidence interval for the exceedance rate to
have maximum absolute width below a frozen tolerance.

Status:

    Q1_ABSOLUTE_INTERVAL_WIDTH =
        CANDIDATE

This requires later decisions for:

- interval construction;
- confidence level;
- maximum permitted width;
- dependence treatment;
- minimum support.

### Q2 - One-sided upper-bound criterion

Require a prospectively frozen one-sided upper confidence bound on the true
exceedance rate.

Status:

    Q2_ONE_SIDED_UPPER_BOUND =
        CANDIDATE

A candidate threshold would need to demonstrate that the upper bound remains
within the later frozen tolerated exceedance rate.

This architecture is naturally conservative but still requires:

- confidence level;
- valid dependence treatment;
- support requirements;
- target exceedance rate.

### Q3 - Relative precision criterion

Require uncertainty to be bounded relative to the target exceedance rate.

Status:

    Q3_RELATIVE_PRECISION =
        CANDIDATE

This may become unstable or excessively demanding when the target rate is
small.

### Q4 - Deterministic support-only criterion

Require only fixed minimum observation counts and temporal breadth, without
explicit statistical uncertainty quantification.

Status:

    Q4_SUPPORT_ONLY =
        CANDIDATE

This is simpler but provides weaker direct authority that the calibrated
exceedance rate is sufficiently precise.

### Q5 - Result-dependent precision stopping

Inspect calibration results and continue collecting evidence until the observed
threshold appears sufficiently stable or favorable.

Status:

    Q5_RESULT_DEPENDENT_PRECISION_STOPPING =
        PROHIBITED

## Dependence boundary

Canonical exposure minutes are temporally dependent.

Generation-2D must not assume minute-level IID observations merely because the
primary metric is defined per exposure minute.

Therefore:

    MINUTE_LEVEL_IID_ASSUMPTION =
        PROHIBITED

Any uncertainty method must explicitly address temporal dependence or use a
scientifically justified conservative structure.

## Binomial shortcut prohibition

A simple IID binomial confidence interval over all eligible exposure minutes is
not automatically authorized.

Therefore:

    IID_BINOMIAL_INTERVAL_OVER_EXPOSURE_MINUTES =
        NOT_AUTHORIZED

Such a method would require separate evidence that its stochastic assumptions
are scientifically defensible.

## Calendar support remains distinct

Statistical precision and temporal breadth are separate requirements.

A very large number of exposure minutes from a narrow interval must not
automatically satisfy the supported-month requirement.

Therefore later calibration authority must jointly define:

- statistical precision;
- minimum supported calendar months;
- minimum eligible exposure minutes;
- any per-month support requirement.

## Precision architecture adjudication

The primary Generation-2D M1 precision architecture is:

    M1_PRECISION_ARCHITECTURE =
        Q2_ONE_SIDED_UPPER_BOUND

Q1 is retained as:

    Q1_ABSOLUTE_INTERVAL_WIDTH =
        SECONDARY_PRECISION_DIAGNOSTIC

Q3 is:

    Q3_RELATIVE_PRECISION =
        DEFERRED

Q4 remains a required support concept but is:

    Q4_SUPPORT_ONLY =
        INSUFFICIENT_AS_PRIMARY_PRECISION_ARCHITECTURE

Q5 remains:

    Q5_RESULT_DEPENDENT_PRECISION_STOPPING =
        PROHIBITED

The Q2 selection freezes only the direction and form of uncertainty authority.

It does not freeze:

- the confidence method;
- the confidence level;
- the target exceedance rate;
- the numerical precision tolerance;
- minimum supported months;
- minimum eligible exposure minutes;
- the calibration month count;
- the numerical P3 threshold.

## Required future decisions

Before support thresholds or month count may be frozen, later adjudication must
resolve:

    M1_PRECISION_ARCHITECTURE =
        Q2_ONE_SIDED_UPPER_BOUND

    M1_CONFIDENCE_METHOD =
        UNRESOLVED

    M1_CONFIDENCE_LEVEL =
        UNRESOLVED

    M1_PRECISION_TOLERANCE =
        UNRESOLVED

    P3_CALIBRATION_TARGET_VALUE =
        UNRESOLVED

Only after these are resolved can required exposure-minute support and
supported-month breadth be scientifically derived or justified.

## Anti-adaptation rules

Precision requirements must be frozen before calibration evidence is consumed.

They must not be changed because:

- the resulting threshold is inconvenient;
- the threshold rejects too many trades;
- retained trade count is low;
- realized return is unfavorable;
- realized return is favorable;
- support is insufficient;
- the calibration horizon appears too long.

Therefore:

    RESULT_DEPENDENT_PRECISION_CHANGE =
        PROHIBITED

    RESULT_DEPENDENT_SUPPORT_RELAXATION =
        PROHIBITED

    RESULT_DEPENDENT_HORIZON_EXTENSION =
        PROHIBITED

## Evidence-role preservation

Generation-2C remains:

    DESIGN_EVIDENCE_ONLY

Generation-2C observed exceedance frequencies, p95, p99, maxima, or exposure
episodes must not be used to choose the precision tolerance or confidence
level.

## Current disposition

At this boundary:

    P3_THRESHOLD_CALIBRATION_METHOD =
        M1_FIXED_EXCEEDANCE_RATE_TARGET

    M1_PRECISION_ARCHITECTURE =
        UNRESOLVED

    M1_CONFIDENCE_METHOD =
        UNRESOLVED

    M1_CONFIDENCE_LEVEL =
        UNRESOLVED

    M1_PRECISION_TOLERANCE =
        UNRESOLVED

    MINUTE_LEVEL_IID_ASSUMPTION =
        PROHIBITED

    IID_BINOMIAL_INTERVAL_OVER_EXPOSURE_MINUTES =
        NOT_AUTHORIZED

    CALIBRATION_MINIMUM_SUPPORTED_MONTHS =
        UNRESOLVED

    CALIBRATION_MINIMUM_ELIGIBLE_EXPOSURE_MINUTES =
        UNRESOLVED

    CALIBRATION_MONTH_COUNT =
        UNRESOLVED

    P3_CALIBRATION_TARGET_VALUE =
        UNRESOLVED

    P3_NUMERICAL_RISK_BUDGET_LIMIT =
        UNRESOLVED

    P3_CALIBRATION_EXECUTION =
        NOT_AUTHORIZED

    GENERATION_2D_EVALUATION =
        NOT_AUTHORIZED

No numerical precision requirement is selected.

No support threshold is selected.

No calibration horizon is selected.

No P3 numerical threshold is selected.

No calibration or evaluation execution is authorized.
