# Generation-2D P3 Threshold Calibration Method Adjudication

## Status

SCIENTIFIC DECISION - PRE-CALIBRATION

This decision selects the primary calibration-method class for the Generation-2D
P3 aggregate arithmetic full-ATR risk-budget policy.

It does not select a numerical P3 risk-budget limit.

It does not select a numerical exceedance-rate target.

It does not authorize calibration execution.

It does not authorize Generation-2D evaluation.

## Governing policy class

The selected operational-policy class remains:

    P3 = HARD_AGGREGATE_ARITHMETIC_RISK_BUDGET_CONSTRAINT

The constrained quantity is the frozen simultaneous arithmetic full-ATR
risk-budget representation inherited from Generation-2C.

This quantity remains a portfolio-capacity proxy.

It is not broker margin, portfolio VaR, expected loss, realized drawdown, or
required cash capital.

## Candidate calibration methods reviewed

The candidate calibration methods were:

    M1 = FIXED_EXCEEDANCE_RATE_TARGET
    M2 = FIXED_ADMITTED_TRADE_RETENTION_TARGET
    M3 = FIXED_REALIZED_ACCOUNTING_LOSS_CRITERION
    M4 = MULTI_OBJECTIVE_CALIBRATION
    M5 = HISTORICAL_PERFORMANCE_OPTIMIZATION

M5 is prohibited.

## Selected primary calibration method

The primary Generation-2D P3 calibration method is:

    P3_THRESHOLD_CALIBRATION_METHOD =
        FIXED_EXCEEDANCE_RATE_TARGET

The primary calibration metric is:

    P3_CALIBRATION_PRIMARY_METRIC =
        CAPACITY_EXCEEDANCE_RATE

The numerical target remains:

    P3_CALIBRATION_TARGET_VALUE =
        UNRESOLVED

The numerical portfolio threshold remains:

    P3_NUMERICAL_RISK_BUDGET_LIMIT =
        UNRESOLVED

## Scientific rationale

P3 is explicitly a portfolio-capacity constraint expressed in simultaneous
arithmetic full-ATR risk-budget units.

A fixed exceedance-rate calibration target therefore measures the frequency
with which observed calibration demand would exceed a candidate portfolio
capacity limit.

This directly addresses the scientific object P3 is intended to control.

It does not require introducing:

- broker margin assumptions;
- mark-to-market loss semantics;
- portfolio VaR;
- an acceptable drawdown threshold;
- a portfolio loss-tolerance threshold;
- strategy profitability optimization;
- realized-return optimization.

## M2 disposition

Admitted-trade retention is not selected as the primary calibration criterion.

Its role is:

    M2_ADMITTED_TRADE_RETENTION =
        SECONDARY_DIAGNOSTIC

Retention measures the operational consequence of a capacity constraint.

It does not independently establish how much aggregate portfolio risk-budget
demand is acceptable.

It may later be reported prospectively under a frozen diagnostic contract.

It must not replace the primary exceedance-rate criterion after calibration
results are observed.

## M3 disposition

The realized-accounting loss criterion is:

    M3_REALIZED_ACCOUNTING_LOSS_CRITERION =
        NOT_CURRENTLY_AUTHORIZED

The repository currently contains no independently justified portfolio
loss-tolerance or drawdown-tolerance authority capable of defining a primary
P3 calibration target.

The fixed normalized capital denominator does not itself create such a
tolerance.

Generation-2C historical outcomes must not be used to invent one.

## M4 disposition

Multi-objective calibration is:

    M4_MULTI_OBJECTIVE_CALIBRATION =
        DEFERRED

A multi-objective method would introduce additional weights, ordering,
tie-breaking, or acceptance logic before a single-object primary calibration
has been independently evaluated.

No such complexity is required at this boundary.

## M5 disposition

Historical performance optimization is:

    M5_HISTORICAL_PERFORMANCE_OPTIMIZATION =
        PROHIBITED

Calibration must not select the P3 threshold by maximizing or preserving:

- portfolio return;
- strategy return;
- win rate;
- profit factor;
- drawdown performance;
- strategy retention for profitability;
- historical Generation-2C performance;
- future calibration performance.

## Exceedance definition boundary

The exact exceedance-rate estimator and denominator must be frozen before
calibration execution.

At minimum, a later contract must define:

- the canonical calibration observation unit;
- the exact candidate-threshold comparison rule;
- treatment of threshold equality;
- supported and unsupported observations;
- calendar aggregation if any;
- missing-data behavior;
- invalid-data behavior;
- Decimal arithmetic;
- deterministic ordering;
- minimum support;
- calibration horizon;
- stopping rule.

This document does not resolve those matters.

## No retrospective threshold authority

Generation-2C p95, p99, maximum, or any other observed portfolio statistic must
not become the numerical P3 threshold.

Generation-2C may identify the relevant risk dimension only.

It may not determine:

- the exceedance-rate target;
- the numerical risk-budget limit;
- the calibration duration;
- minimum support;
- an acceptance threshold.

## Evidence architecture preservation

The previously selected threshold-authority architecture remains:

    P3_NUMERICAL_THRESHOLD_AUTHORITY_CLASS =
        T4_FUTURE_CALIBRATION_THEN_EVALUATION

Therefore future calibration evidence and later evaluation evidence must remain
scientifically separated.

Calibration evidence used to select the P3 numerical limit is permanently
ineligible to serve as independent Generation-2D evaluation evidence for that
selected limit.

## Current decision state

At this boundary:

    P3_THRESHOLD_CALIBRATION_METHOD =
        FIXED_EXCEEDANCE_RATE_TARGET

    P3_CALIBRATION_PRIMARY_METRIC =
        CAPACITY_EXCEEDANCE_RATE

    M2_ADMITTED_TRADE_RETENTION =
        SECONDARY_DIAGNOSTIC

    M3_REALIZED_ACCOUNTING_LOSS_CRITERION =
        NOT_CURRENTLY_AUTHORIZED

    M4_MULTI_OBJECTIVE_CALIBRATION =
        DEFERRED

    M5_HISTORICAL_PERFORMANCE_OPTIMIZATION =
        PROHIBITED

    P3_CALIBRATION_TARGET_VALUE =
        UNRESOLVED

    P3_NUMERICAL_RISK_BUDGET_LIMIT =
        UNRESOLVED

    CALIBRATION_MINIMUM_SUPPORTED_MONTHS =
        UNRESOLVED

    CALIBRATION_MINIMUM_EVENT_SUPPORT =
        UNRESOLVED

    CALIBRATION_MONTH_COUNT =
        UNRESOLVED

    P3_CALIBRATION_EXECUTION =
        NOT_AUTHORIZED

    GENERATION_2D_EVALUATION =
        NOT_AUTHORIZED

No numerical threshold is selected.

No exceedance-rate target is selected.

No calibration data are consumed.

No evaluation data are consumed.

No production execution is authorized.
