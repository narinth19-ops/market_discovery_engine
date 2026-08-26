# Generation-2D T4 Calibration Window Decision Surface

## Status

DESIGN DECISION SURFACE - NO DATA AUTHORITY

This document defines the unresolved temporal decisions required before the
future Generation-2D P3 calibration population may be authorized.

It does not authorize calibration data consumption.

It does not authorize evaluation data consumption.

It does not select a P3 numerical threshold.

## Required decision order

The temporal calibration contract must freeze, in order:

1. calibration eligibility cutoff;
2. calibration start rule;
3. calibration horizon;
4. calibration completion rule;
5. calibration stopping rule;
6. transition from calibration to evaluation eligibility.

These decisions must be frozen before calibration outcomes are inspected.

## Calibration eligibility cutoff

Current status:

    CALIBRATION_ELIGIBILITY_CUTOFF = UNRESOLVED

The cutoff must be prospective.

No timestamp may be selected because subsequent market behavior is favorable.

## Calibration horizon

Current status:

    CALIBRATION_HORIZON = UNRESOLVED

Candidate horizon forms may include:

    FIXED_CALENDAR_DURATION = CANDIDATE

    FIXED_COMPLETE_MONTH_COUNT = CANDIDATE

    FIXED_OBSERVATION_COUNT = CANDIDATE

No duration or count is selected here.

The horizon must not expand or contract based on observed calibration outcomes.

## Calibration stopping rule

Current status:

    CALIBRATION_STOPPING_RULE = UNRESOLVED

Primary admissible architecture:

    FIXED_HORIZON_NO_EARLY_STOPPING = CANDIDATE

Result-dependent early stopping is prohibited.

    RESULT_DEPENDENT_EARLY_STOPPING = PROHIBITED

## Calibration completeness

A later contract must define how incomplete terminal periods are treated.

Current status:

    PARTIAL_TERMINAL_PERIOD_POLICY = UNRESOLVED

## Evaluation separation

Evaluation evidence must begin only under a separately frozen eligibility rule.

Calibration evidence must never become independent evaluation evidence.

Current status:

    CALIBRATION_TO_EVALUATION_TRANSITION = UNRESOLVED

## Current disposition

    CALIBRATION_ELIGIBILITY_CUTOFF = UNRESOLVED

    CALIBRATION_HORIZON = UNRESOLVED

    CALIBRATION_STOPPING_RULE = UNRESOLVED

    PARTIAL_TERMINAL_PERIOD_POLICY = UNRESOLVED

    CALIBRATION_TO_EVALUATION_TRANSITION = UNRESOLVED

    P3_NUMERICAL_RISK_BUDGET_LIMIT = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    P3_EVALUATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No future data may be consumed under this document.
