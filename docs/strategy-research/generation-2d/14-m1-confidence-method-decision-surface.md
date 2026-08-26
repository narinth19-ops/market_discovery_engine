# Generation-2D M1 Confidence Method Decision Surface

## Status

DESIGN DECISION SURFACE - PRE-CALIBRATION

This document defines the scientific alternatives for constructing the
one-sided upper uncertainty bound required by the frozen M1 precision
architecture.

The frozen precision architecture is:

    M1_PRECISION_ARCHITECTURE =
        Q2_ONE_SIDED_UPPER_BOUND

This document does not select the confidence method.

It does not select a confidence level.

It does not select a calibration target value.

It does not select a numerical P3 threshold.

It does not authorize calibration or evaluation.

## Scientific object

For a prospectively fixed candidate P3 capacity threshold, calibration observes
whether each eligible calibration observation exceeds that threshold.

The primary calibration quantity is an exceedance rate.

The scientific uncertainty question is:

> What upper bound can be placed on the underlying exceedance rate without
> relying on scientifically unjustified independence assumptions?

Only the adverse upper direction is primary.

## Dependence boundary

Canonical exposure-minute observations are temporally dependent.

Therefore:

    MINUTE_LEVEL_IID_ASSUMPTION = PROHIBITED

A confidence method must not treat every exposure minute as an independent
Bernoulli trial unless a separate accepted scientific contract establishes that
assumption.

No such authority currently exists.

## Candidate confidence-method classes

### C1 - Naive minute-level exact binomial upper bound

Each eligible exposure minute is treated as an independent Bernoulli trial.

Scientific assessment:

    C1_NAIVE_MINUTE_BINOMIAL =
        PROHIBITED

Reason:

The required minute-level IID assumption is not authorized.

### C2 - Complete-month aggregation

Calibration evidence is reduced to prospectively defined complete-month
quantities before uncertainty is evaluated.

Possible month-level objects could include:

- monthly exceedance fraction;
- monthly indicator of exceeding a later frozen criterion;
- another prospectively defined monthly statistic.

Scientific advantages:

- aligns with the already selected complete-month calibration horizon form;
- reduces direct minute-level pseudo-replication;
- gives calendar-based dependence units.

Scientific limitations:

- the exact monthly stochastic object remains unresolved;
- month-level independence must not be assumed automatically;
- small supported-month counts may make finite-sample uncertainty wide.

Therefore:

    C2_COMPLETE_MONTH_AGGREGATION =
        CANDIDATE

### C3 - Dependence-aware block resampling

A prospectively frozen block/bootstrap or related time-series resampling method
could estimate a one-sided upper bound while preserving short-range temporal
dependence.

Scientific advantages:

- explicitly addresses dependence;
- can operate on richer within-month information.

Scientific limitations:

- block definition is itself scientifically material;
- block length and resampling design must be frozen before calibration;
- calibration validity would require separate validation;
- result-dependent block selection is prohibited.

Therefore:

    C3_DEPENDENCE_AWARE_BLOCK_METHOD =
        CANDIDATE

### C4 - Deterministic conservative bound

A valid analytical or deterministic bound may be used if it can be justified
without an unapproved stochastic independence assumption.

Scientific advantages:

- strongest determinism;
- avoids Monte Carlo and tuning.

Scientific limitations:

- may be very conservative;
- no current accepted deterministic bound has yet been established for this
  Generation-2D object.

Therefore:

    C4_DETERMINISTIC_CONSERVATIVE_BOUND =
        CANDIDATE_IF_JUSTIFIED

### C5 - Result-dependent method selection

Choosing the confidence method after inspecting which method produces the most
favorable threshold or shortest calibration horizon is prohibited.

Therefore:

    C5_RESULT_DEPENDENT_METHOD_SELECTION =
        PROHIBITED

## Required adjudication criteria

The confidence-method decision must consider:

1. dependence validity;
2. finite-sample behavior;
3. compatibility with complete-month calibration;
4. deterministic reproducibility;
5. validation burden;
6. support requirements;
7. adaptation resistance;
8. whether the method preserves a one-sided upper-bound interpretation.

## Required downstream decisions

Before calibration may execute, later contracts must freeze:

- the selected confidence method;
- the stochastic or deterministic observation unit;
- any block or aggregation semantics;
- confidence level;
- finite-sample convention;
- minimum supported months;
- minimum eligible exposure-minute support;
- invalid / insufficient-support behavior;
- numerical calibration target;
- numerical P3 threshold-selection rule.

## Current disposition

At this decision surface:

    M1_PRECISION_ARCHITECTURE =
        Q2_ONE_SIDED_UPPER_BOUND

    M1_CONFIDENCE_METHOD =
        UNRESOLVED

    M1_CONFIDENCE_LEVEL =
        UNRESOLVED

    C1_NAIVE_MINUTE_BINOMIAL =
        PROHIBITED

    C2_COMPLETE_MONTH_AGGREGATION =
        CANDIDATE

    C3_DEPENDENCE_AWARE_BLOCK_METHOD =
        CANDIDATE

    C4_DETERMINISTIC_CONSERVATIVE_BOUND =
        CANDIDATE_IF_JUSTIFIED

    C5_RESULT_DEPENDENT_METHOD_SELECTION =
        PROHIBITED

    CALIBRATION_MINIMUM_SUPPORTED_MONTHS =
        UNRESOLVED

    CALIBRATION_MINIMUM_EVENT_SUPPORT =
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

No confidence method is selected.

No confidence level is selected.

No numerical threshold is selected.

No calibration data consumption is authorized.

No Generation-2D evaluation is authorized.

## Scientific adjudication

The Generation-2D M1 primary confidence architecture is:

    M1_CONFIDENCE_METHOD =
        C3_DEPENDENCE_AWARE_MONTH_LEVEL_METHOD

The stochastic evidence unit supplied to that method is the prospectively
frozen complete-calendar-month series.

Therefore:

    C1_NAIVE_MINUTE_BINOMIAL =
        PROHIBITED

    C2_COMPLETE_MONTH_AGGREGATION =
        REQUIRED_STOCHASTIC_REPRESENTATION

    C3_DEPENDENCE_AWARE_BLOCK_METHOD =
        SELECTED_PRIMARY_ARCHITECTURE

    C4_DETERMINISTIC_CONSERVATIVE_BOUND =
        DEFERRED_UNLESS_SEPARATELY_JUSTIFIED

    C5_RESULT_DEPENDENT_METHOD_SELECTION =
        PROHIBITED

Complete-month aggregation alone is not sufficient confidence authority because
serial dependence across calendar months must remain admissible.

Selection of C3 does not yet select:

- HAC versus block bootstrap versus another dependence-aware construction;
- kernel;
- bandwidth;
- block definition;
- block length;
- resample count;
- reference distribution;
- finite-sample correction;
- confidence level.

Those remain separate prospective scientific decisions.

Current unresolved authority remains:

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

    M1_CONFIDENCE_LEVEL = UNRESOLVED

    P3_NUMERICAL_RISK_BUDGET_LIMIT = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED
