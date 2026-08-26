# Generation-2D P3 Numerical Threshold Authority Decision Surface

## Status

DESIGN DECISION SURFACE - PRE-THRESHOLD AUTHORITY

The primary Generation-2D operational policy class is:

    P3_HARD_AGGREGATE_ARITHMETIC_RISK_BUDGET_CONSTRAINT

The same-timestamp admission rule is already frozen as:

    ALL_OR_NONE_BATCH_ADMISSION

This document does not select the numerical P3 threshold.

## Scientific question

What evidence and authority may legitimately determine the numerical
simultaneous full-ATR risk-budget limit without selecting that limit from
researcher-exposed Generation-2C outcomes?

## Prohibited threshold source

The following cannot determine the P3 numerical threshold:

    GENERATION_2C_RESULT_DERIVED_THRESHOLD = PROHIBITED

This includes direct or transformed use of observed Generation-2C:

- maximum;
- p99;
- p95;
- mean;
- median;
- yearly maxima;
- episode maxima;
- concentration statistics;
- strategy contribution statistics.

Generation-2C may identify the risk-budget dimension as scientifically
important but may not determine its passing value.

## Candidate threshold-authority classes

### T1 - Externally justified fixed threshold

A threshold fixed from an external scientific, economic, regulatory, or
operational requirement that was not selected from Generation-2C outcomes.

Status:

    T1_EXTERNAL_FIXED_THRESHOLD = CANDIDATE

### T2 - Analytical threshold

A threshold derived from a prospectively frozen mathematical or accounting
constraint independent of realized Generation-2C outcomes.

Status:

    T2_ANALYTICAL_THRESHOLD = CANDIDATE

### T3 - Separate calibration evidence

A threshold selected using evidence explicitly designated as calibration
evidence and excluded from independent evaluation claims.

Status:

    T3_SEPARATE_CALIBRATION_EVIDENCE = CANDIDATE

### T4 - Future unseen calibration then later unseen evaluation

A threshold selected from future unseen calibration evidence followed by a
separate future unseen evaluation population.

Status:

    T4_FUTURE_CALIBRATION_THEN_EVALUATION = CANDIDATE

### T5 - Generation-2C retrospective threshold selection

A threshold selected because it would have performed acceptably on
Generation-2C historical results.

Status:

    T5_GENERATION_2C_RETROSPECTIVE_SELECTION = PROHIBITED

## Calibration / evaluation separation

If threshold calibration is required:

    CALIBRATION_EVIDENCE_ROLE = MUST_BE_EXPLICIT

    EVALUATION_EVIDENCE_ROLE = MUST_BE_SEPARATE

Evidence used to select the numerical threshold must not subsequently be
described as independent evaluation evidence for that same selected threshold.

## Threshold search boundary

No threshold grid, optimization, percentile search, profitability search,
drawdown minimization, or capacity-utilization optimization is authorized by
this document.

Therefore:

    THRESHOLD_GRID_SEARCH = NOT_AUTHORIZED

    THRESHOLD_OPTIMIZATION = NOT_AUTHORIZED

    RESULT_DEPENDENT_THRESHOLD_SELECTION = PROHIBITED

## Accounting compatibility

Any future numerical P3 threshold must operate within the frozen Generation-2D
accounting model and must not alter:

- fixed normalized capital base;
- frozen trade position multipliers;
- target risk fraction;
- no-compounding semantics;
- gross-only accounting;
- realized-only accounting;
- no cross-strategy netting;
- same-timestamp all-or-none admission.

## Broker boundary

The P3 threshold remains an arithmetic full-ATR risk-budget constraint.

It must not be labeled:

- broker margin;
- required cash capital;
- liquidation threshold;
- portfolio VaR;
- expected loss;
- safe leverage.

Such claims require separate authority.

## Decision dependency

The next scientific decision must select the threshold-authority class before
any numerical threshold is chosen.

Required order:

    THRESHOLD_AUTHORITY_CLASS
        ->
    CALIBRATION_OR_EXTERNAL_EVIDENCE_CONTRACT
        ->
    NUMERICAL_P3_THRESHOLD
        ->
    PRIMARY_DECISION_METRICS
        ->
    ACCEPTANCE_REJECTION_CRITERIA
        ->
    EVALUATION_EVIDENCE_CONTRACT
        ->
    EXECUTION_AUTHORITY

## Current disposition

    PRIMARY_OPERATIONAL_POLICY_CLASS =
        P3_HARD_AGGREGATE_ARITHMETIC_RISK_BUDGET_CONSTRAINT

    P3_NUMERICAL_THRESHOLD_AUTHORITY_CLASS =
        UNRESOLVED

    P3_NUMERICAL_RISK_BUDGET_LIMIT =
        UNRESOLVED

    GENERATION_2C_RESULT_DERIVED_THRESHOLD =
        PROHIBITED

    THRESHOLD_GRID_SEARCH =
        NOT_AUTHORIZED

    THRESHOLD_OPTIMIZATION =
        NOT_AUTHORIZED

    RESULT_DEPENDENT_THRESHOLD_SELECTION =
        PROHIBITED

    CALIBRATION_EVIDENCE_SOURCE =
        UNRESOLVED

    EVALUATION_EVIDENCE_SOURCE =
        UNRESOLVED

    ACCEPTANCE_CRITERIA =
        UNRESOLVED

    GENERATION_2D_EVALUATION =
        NOT_AUTHORIZED

No numerical P3 threshold is selected.

No evaluation is authorized.

No production execution is authorized.
