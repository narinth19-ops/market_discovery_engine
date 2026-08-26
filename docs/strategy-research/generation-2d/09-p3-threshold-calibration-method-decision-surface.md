# Generation-2D P3 Threshold Calibration Method Decision Surface

## Status

DESIGN DECISION SURFACE - PRE-CALIBRATION

This document defines the scientific decision surface for selecting the method
by which a future Generation-2D P3 simultaneous full-ATR risk-budget threshold
may be calibrated.

It does not select a numerical threshold.

It does not authorize calibration execution.

It does not authorize Generation-2D evaluation.

Generation-2C remains design evidence only.

## Upstream policy authority

The selected primary Generation-2D operational-policy class is P3:

    HARD_AGGREGATE_ARITHMETIC_RISK_BUDGET_CONSTRAINT

P3 constrains the simultaneous arithmetic full-ATR risk-budget representation.

The frozen per-trade risk unit remains inherited from Generation-2B sizing
semantics.

The per-trade target risk fraction does not itself define the portfolio
threshold.

Therefore:

    PER_TRADE_RISK_UNIT != PORTFOLIO_RISK_TOLERANCE

## Scientific calibration question

The future calibration experiment must answer:

> Given an independently authorized calibration evidence population, by what
> prospectively frozen rule should one numerical P3 portfolio risk-budget
> threshold be selected for later independent evaluation?

The calibration method must be frozen before calibration outcomes are
inspected.

## Calibration object

The object to be selected is exactly one scalar threshold:

    P3_NUMERICAL_RISK_BUDGET_LIMIT

The threshold operates on the frozen simultaneous arithmetic full-ATR
risk-budget quantity.

It is not:

- broker margin;
- portfolio VaR;
- expected loss;
- realized drawdown;
- leverage;
- required cash capital.

## Candidate method classes

### M1 - Fixed exceedance-rate target

Select the threshold such that the calibration population has a prospectively
specified maximum tolerated frequency of capacity exceedance.

This requires freezing before calibration:

- the exceedance definition;
- tolerated exceedance rate;
- statistical estimation rule;
- uncertainty treatment;
- minimum support.

No tolerated exceedance rate is selected here.

### M2 - Fixed admitted-trade retention target

Select the threshold to satisfy a prospectively specified minimum fraction of
eligible trades admitted by P3 during calibration.

This requires freezing:

- admission denominator;
- retention metric;
- tolerated rejection rate;
- tie and same-timestamp semantics;
- minimum support.

No retention target is selected here.

### M3 - Fixed realized-accounting loss criterion

Select the threshold using a prospectively defined property of the frozen
Generation-2D realized additive accounting path.

This would require an explicit loss or drawdown acceptance criterion independent
of the observed calibration outcome.

No such criterion is currently authorized.

### M4 - Multi-objective calibration

Select a threshold using more than one prospectively frozen calibration
criterion.

Examples could combine capacity exceedance and trade retention.

This increases tuning and multiplicity risk and requires explicit dominance,
tie-breaking, and failure semantics.

No multi-objective rule is authorized here.

### M5 - Optimization for best historical performance

Select the threshold that maximizes return, minimizes drawdown, improves profit
factor, or otherwise produces the most favorable calibration performance.

This method is prohibited for the primary Generation-2D calibration.

Therefore:

    M5_HISTORICAL_PERFORMANCE_OPTIMIZATION = PROHIBITED

## Required method properties

Any admissible calibration method must be:

- prospectively frozen;
- deterministic;
- based only on authorized calibration evidence;
- independent of Generation-2C threshold values;
- independent of later evaluation evidence;
- free from result-dependent horizon extension;
- free from strategy removal;
- free from portfolio weighting;
- free from leverage optimization;
- compatible with exact Decimal semantics;
- compatible with fail-closed insufficient-support behavior.

## Calibration versus evaluation

The numerical threshold selected during calibration becomes frozen before
Generation-2D evaluation begins.

After calibration completes:

- the threshold may not be altered using evaluation evidence;
- the policy class may not be changed;
- the calibration method may not be replaced;
- the calibration window may not be extended based on the selected value;
- Generation-2C may not be reused to justify a replacement threshold.

## Current method decision

The following remain unresolved:

    P3_THRESHOLD_CALIBRATION_METHOD = UNRESOLVED

    P3_CALIBRATION_PRIMARY_METRIC = UNRESOLVED

    P3_CALIBRATION_TARGET_VALUE = UNRESOLVED

    P3_CALIBRATION_UNCERTAINTY_RULE = UNRESOLVED

    P3_CALIBRATION_MINIMUM_SUPPORTED_MONTHS = UNRESOLVED

    P3_CALIBRATION_MINIMUM_EVENT_SUPPORT = UNRESOLVED

    P3_NUMERICAL_RISK_BUDGET_LIMIT = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No numerical threshold is selected.

No calibration evidence is consumed.

No Generation-2D evaluation is authorized.
