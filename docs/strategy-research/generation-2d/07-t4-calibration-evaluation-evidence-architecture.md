# Generation-2D T4 Calibration / Evaluation Evidence Architecture

## Status

DESIGN CONTRACT - FUTURE EVIDENCE SEPARATION

This contract defines the evidence architecture required by the selected
T4_FUTURE_CALIBRATION_THEN_EVALUATION threshold authority.

It does not authorize data consumption.

It does not select a numerical P3 threshold.

It does not authorize Generation-2D evaluation.

## Required evidence sequence

The only permitted sequence is:

    FUTURE_CALIBRATION_POPULATION
        ->
    FROZEN_P3_NUMERICAL_THRESHOLD
        ->
    SEPARATE_FUTURE_EVALUATION_POPULATION

Calibration evidence and evaluation evidence must be disjoint in scientific
role and custody.

## Calibration population

The calibration population must be prospectively defined before any calibration
outcome is inspected.

Required unresolved fields are:

    CALIBRATION_ELIGIBILITY_CUTOFF = UNRESOLVED

    CALIBRATION_POPULATION = UNRESOLVED

    CALIBRATION_HORIZON = UNRESOLVED

    CALIBRATION_STOPPING_RULE = UNRESOLVED

    CALIBRATION_CUSTODY_RULE = UNRESOLVED

    CALIBRATION_THRESHOLD_SELECTION_RULE = UNRESOLVED

Calibration evidence may be used only to determine the numerical P3 threshold
under a separately frozen threshold-selection contract.

It may not later be represented as independent evaluation evidence.

## Evaluation population

The evaluation population must be prospectively defined before evaluation
begins.

Required unresolved fields are:

    EVALUATION_ELIGIBILITY_CUTOFF = UNRESOLVED

    EVALUATION_POPULATION = UNRESOLVED

    EVALUATION_HORIZON = UNRESOLVED

    EVALUATION_STOPPING_RULE = UNRESOLVED

    EVALUATION_CUSTODY_RULE = UNRESOLVED

    EVALUATION_ACCEPTANCE_CRITERIA = UNRESOLVED

The evaluation population must not contain evidence already consumed for P3
threshold calibration.

## Researcher-exposed historical evidence

Generation-2C and the researcher-exposed 2015-2026 population remain:

    DESIGN_EVIDENCE_ONLY

They must not be relabeled as:

- future calibration evidence;
- independent Generation-2D evaluation evidence;
- untouched holdout evidence.

## Custody boundary

Calibration and evaluation evidence require auditable custody.

Before either population may be consumed, later contracts must define:

- source provenance;
- eligibility cutoff;
- ingestion authority;
- exposure logging;
- artifact identity;
- immutable manifest;
- revision policy;
- accidental exposure handling.

Accidental premature inspection must fail closed for the affected scientific
role.

## Threshold boundary

At this stage:

    P3_NUMERICAL_RISK_BUDGET_LIMIT = UNRESOLVED

The threshold must not be chosen from Generation-2C p95, p99, maximum,
concurrency, episode, exposure, or risk-budget statistics.

## Execution boundary

At this stage:

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    P3_EVALUATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No calibration data may be consumed.

No evaluation data may be consumed.

No numerical threshold may be selected.

No Generation-2C artifact may be modified.
