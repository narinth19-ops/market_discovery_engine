# Generation-2D P3 Threshold Authority Class Adjudication

## Status

DESIGN DECISION - THRESHOLD AUTHORITY ARCHITECTURE ONLY

This decision selects the scientific authority architecture by which a future
numerical P3 simultaneous full-ATR risk-budget threshold may be established.

It does not select the numerical threshold itself.

It does not authorize Generation-2D evaluation or production execution.

## Adjudication

The reviewed authority classes have the following dispositions:

    T1_EXTERNAL_FIXED_THRESHOLD =
        NOT_CURRENTLY_AVAILABLE

    T2_ANALYTICAL_THRESHOLD =
        NOT_CURRENTLY_AVAILABLE_UNDER_EXISTING_AUTHORITY

    T3_SEPARATE_CALIBRATION_EVIDENCE =
        NOT_CURRENTLY_AUTHORIZED_FOR_GENERATION_2D

    T4_FUTURE_CALIBRATION_THEN_EVALUATION =
        SELECTED_AUTHORITY_ARCHITECTURE

    T5_GENERATION_2C_RETROSPECTIVE_SELECTION =
        PROHIBITED

T4 is selected because it preserves explicit separation between threshold
calibration evidence and subsequent independent evaluation evidence.

This selection is an architecture decision only.

## T4 evidence sequence

The required sequence is:

    FUTURE_CALIBRATION_EVIDENCE
        ->
    FROZEN_P3_NUMERICAL_THRESHOLD
        ->
    SEPARATE_FUTURE_EVALUATION_EVIDENCE

Calibration evidence consumed to select the P3 threshold must never later be
represented as independent Generation-2D evaluation evidence.

## Required future contracts

Before any calibration data are inspected, separate authority must freeze:

- calibration eligibility cutoff;
- calibration evidence population;
- custody and exposure rules;
- calibration horizon;
- calibration stopping rule;
- threshold-selection rule;
- missing and invalid evidence handling;
- deterministic identity and provenance.

Before independent evaluation begins, separate authority must freeze:

- evaluation eligibility cutoff;
- evaluation evidence population;
- evaluation horizon;
- evaluation stopping rule;
- primary decision metrics;
- acceptance and rejection criteria;
- insufficient-evidence behavior;
- deterministic evaluation identities and provenance.

## Generation-2C boundary

Generation-2C remains:

    DESIGN_EVIDENCE_ONLY

Its observed p95, p99, maximum, concurrency, episode, exposure, or risk-budget
values must not select the Generation-2D numerical P3 threshold.

Researcher-exposed 2015-2026 evidence must not be relabeled as independent
Generation-2D evaluation evidence.

## Current authority state

At this boundary:

    P3_THRESHOLD_AUTHORITY_ARCHITECTURE =
        T4_FUTURE_CALIBRATION_THEN_EVALUATION

    P3_NUMERICAL_RISK_BUDGET_LIMIT =
        UNRESOLVED

    P3_CALIBRATION_EVIDENCE =
        NOT_AUTHORIZED

    P3_EVALUATION_EVIDENCE =
        NOT_AUTHORIZED

    GENERATION_2D_ACCEPTANCE_CRITERIA =
        UNRESOLVED

    GENERATION_2D_EVALUATION =
        NOT_AUTHORIZED

No numerical operational threshold is selected.

No calibration execution is authorized.

No evaluation execution is authorized.

No Generation-2C artifact is modified.
