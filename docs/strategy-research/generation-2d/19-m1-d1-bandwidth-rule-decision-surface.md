# Generation-2D M1 D1 Bandwidth-Rule Decision Surface

## Status

DESIGN DECISION SURFACE - D1 BANDWIDTH RULE NOT YET SELECTED

D1 requires a deterministic HAC bandwidth rule.

This document defines the admissible decision surface only.

It does not select D1.

It does not select a numerical bandwidth.

It does not authorize calibration or evaluation.

## Governing boundary

The scientific dependence envelope is already frozen as short-range strong
mixing with finite fourth moment.

Therefore estimator bandwidth is not the maximum dependence lag.

The bandwidth rule must be:

- deterministic;
- prospectively frozen;
- independent of calibration outcomes;
- independent of observed autocorrelation;
- independent of the resulting P3 threshold;
- reproducible from the frozen calibration horizon alone.

## Candidate bandwidth-rule classes

### B1 - Fixed integer bandwidth

A single prospectively frozen positive integer lag count.

Status:

    B1_FIXED_INTEGER_BANDWIDTH = SECONDARY_CANDIDATE

This is simple but requires independent scientific justification for the chosen
integer.

### B2 - Deterministic horizon-only rule

A deterministic function of calibration month count only.

For example, the general form may be:

    L = f(T)

where:

    T = frozen calibration month count

The exact function is not selected here.

Status:

    B2_DETERMINISTIC_HORIZON_RULE = SELECTED_RULE_CLASS

The function must be fixed before calibration data are inspected.

### B3 - Calibration-data-dependent bandwidth

A bandwidth selected from observed autocorrelation, residual dependence,
coverage estimates, or other calibration outcomes.

Status:

    B3_DATA_DEPENDENT_BANDWIDTH = PROHIBITED

### B4 - Result-dependent bandwidth

A bandwidth selected because it produces a preferred:

- confidence bound;
- P3 threshold;
- retained-trade rate;
- portfolio return;
- drawdown;
- acceptance disposition.

Status:

    B4_RESULT_DEPENDENT_BANDWIDTH = PROHIBITED

## Scientific adjudication criteria

Any admissible D1 bandwidth rule must later be judged on:

1. compatibility with the frozen E2/R1B/R2B dependence envelope;
2. deterministic reproducibility;
3. finite-horizon one-sided coverage;
4. stability across the admissible calibration horizons;
5. fail-closed behavior under degenerate variance;
6. absence of outcome-dependent tuning.

The smallest bandwidth is not automatically preferred.

The largest bandwidth is not automatically preferred.

The rule producing the tightest confidence bound is not automatically preferred.

## Current disposition

    D1_BANDWIDTH_RULE = B2_DETERMINISTIC_HORIZON_RULE

    D1_BANDWIDTH_VALUE = 3

    B1_FIXED_INTEGER_BANDWIDTH = SECONDARY_CANDIDATE

    B2_DETERMINISTIC_HORIZON_RULE = SELECTED_RULE_CLASS

    B3_DATA_DEPENDENT_BANDWIDTH = PROHIBITED

    B4_RESULT_DEPENDENT_BANDWIDTH = PROHIBITED

    D1_BANDWIDTH_FUNCTION =
        FLOOR_T_TO_ONE_THIRD

    D1_BANDWIDTH_HORIZON_INPUT =
        36

    D1_BANDWIDTH_DERIVATION =
        floor(36^(Decimal("1") / Decimal("3"))) = 3

    D1_BANDWIDTH_RATIO =
        Decimal("3") / Decimal("36")

    D1_BANDWIDTH_AUTHORITY =
        DETERMINISTIC_FROM_FROZEN_CALIBRATION_HORIZON

    D1_REFERENCE_LAW = UNRESOLVED

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

    M1_CONFIDENCE_LEVEL = UNRESOLVED

    P3_NUMERICAL_RISK_BUDGET_LIMIT = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No numerical bandwidth is selected.

No D1 method authority is selected.

No confidence level is selected.

No threshold or execution authority is opened.
