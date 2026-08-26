# Generation-2D M1 Confidence-Level Decision Surface

## Status

DESIGN DECISION - CONFIDENCE LEVEL FROZEN PROSPECTIVELY

The primary M1 precision architecture requires a one-sided upper confidence
bound on the true calibration exceedance rate.

This document defines the confidence-level decision surface and records the
subsequent prospective adjudication.

It does not select a P3 numerical threshold.

It does not authorize calibration or evaluation.

## Governing scientific object

The primary calibration method is M1:

    FIXED_EXCEEDANCE_RATE_TARGET

The primary precision architecture is:

    ONE_SIDED_UPPER_CONFIDENCE_BOUND

The adverse direction is a larger true exceedance rate.

Therefore the confidence level controls the evidentiary conservatism of the
upper bound.

## Candidate confidence-level classes

### L1 - Conventional one-sided confidence level

A prospectively fixed conventional confidence level such as 95%.

Status:

    L1_CONVENTIONAL_ONE_SIDED_LEVEL = CANDIDATE

### L2 - High one-sided confidence level

A prospectively fixed higher confidence level such as 99%.

Status:

    L2_HIGH_ONE_SIDED_LEVEL = CANDIDATE

### L3 - Simultaneously adjusted confidence level

A confidence level adjusted for a prospectively frozen family of multiple
decision-bearing comparisons.

Status:

    L3_MULTIPLICITY_ADJUSTED_LEVEL = CANDIDATE_IF_MULTIPLE_PRIMARY_DECISIONS

Multiplicity adjustment is not automatically required for a single primary
P3 threshold calibration.

### L4 - Result-dependent confidence level

Selecting the confidence level after observing:

- calibration outcomes;
- resulting confidence-bound width;
- resulting P3 threshold;
- retained-trade rate;
- portfolio performance.

Status:

    L4_RESULT_DEPENDENT_LEVEL = PROHIBITED

## Transfer boundary

Confidence levels used by D37 or other experiments are design precedents only.

They do not automatically become Generation-2D authority.

In particular, a prior 99% or simultaneous confidence rule must not be imported
without establishing that Generation-2D has the same scientific decision
family and error-control objective.

## Required adjudication criteria

The confidence level must be selected prospectively from:

1. the scientific consequence of understating exceedance risk;
2. whether one or multiple primary decisions are being made;
3. required protection against false capacity acceptance;
4. attainable precision at the frozen calibration horizon;
5. compatibility with the selected dependence-aware confidence construction.

The confidence level must not be selected to obtain a preferred threshold.

## Current disposition

    M1_CONFIDENCE_LEVEL = Decimal("0.99")

    L1_CONVENTIONAL_ONE_SIDED_LEVEL = NOT_SELECTED

    L2_HIGH_ONE_SIDED_LEVEL = SELECTED_AT_0.99

    L3_MULTIPLICITY_ADJUSTED_LEVEL =
        NOT_REQUIRED_SINGLE_PRIMARY_DECISION

    L4_RESULT_DEPENDENT_LEVEL = PROHIBITED

    M1_DEPENDENCE_AWARE_CONSTRUCTION =
        D1_HAC_STUDENTIZED_FINITE_HORIZON_CALIBRATED

    P3_NUMERICAL_RISK_BUDGET_LIMIT = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

The one-sided scientific confidence level is frozen at 0.99 independently of
synthetic and P3 outcomes. It is distinct from the 0.95 Monte Carlo
certification confidence.

No numerical P3 threshold is selected.

No calibration or evaluation execution is authorized.
