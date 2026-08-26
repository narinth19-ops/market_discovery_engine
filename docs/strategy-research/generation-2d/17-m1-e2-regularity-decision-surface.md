# Generation-2D M1 E2 Regularity Decision Surface

## Status

DESIGN DECISION SURFACE - PRE-CALIBRATION

The primary dependence envelope is frozen as:

    E2_WEAK_SHORT_RANGE_SERIAL_DEPENDENCE

This document defines the remaining regularity decisions required before
selecting D1 or D2.

## Required regularity dimensions

The exact contract must prospectively resolve:

1. temporal stability / stationarity condition;
2. finite-moment requirement;
3. short-range dependence condition;
4. long-run-variance validity condition;
5. degenerate and near-degenerate behavior;
6. unsupported-month treatment;
7. fail-closed behavior outside the authorized envelope.

## R1 - Temporal stability

Candidate classes:

    R1A_STRICT_STATIONARITY = CANDIDATE
    R1B_MEAN_STABLE_WEAK_DEPENDENCE = CANDIDATE
    R1C_UNRESTRICTED_NONSTATIONARITY = NOT_CURRENTLY_SUPPORTED

Exact class:

    M1_TEMPORAL_REGULARITY = R1B_MEAN_STABLE_WEAK_DEPENDENCE

## R2 - Finite moments

Candidate requirements:

    R2A_FINITE_SECOND_MOMENT = CANDIDATE
    R2B_FINITE_FOURTH_MOMENT = CANDIDATE

Exact requirement:

    M1_FINITE_MOMENT_REQUIREMENT = R2B_FINITE_FOURTH_MOMENT

No moment requirement may be selected from observed calibration outcomes.

## R3 - Short-range dependence

The selected E2 envelope must permit serial dependence while excluding
unrestricted long-range dependence.

Candidate representations include:

- prospectively frozen strong-mixing regularity;
- another mathematically explicit weak-dependence condition;
- a construction-specific condition justified before calibration.

The contract must not infer a finite maximum lag from observed
autocorrelations.

Therefore:

    M1_SHORT_RANGE_DEPENDENCE_CONDITION = STRONG_MIXING_SUM_ALPHA_SQRT_FINITE

    M1_MAXIMUM_DEPENDENCE_LAG = NOT_APPLICABLE_UNDER_STRONG_MIXING_ENVELOPE

## R4 - Long-run variance

Any construction requiring a long-run variance must define behavior when the
required variance is:

- non-finite;
- zero;
- near-degenerate;
- numerically invalid.

No favorable confidence bound may be issued when validity conditions fail.

Therefore:

    M1_LONG_RUN_VARIANCE_REQUIREMENT = UNRESOLVED

    M1_DEGENERATE_VARIANCE_BEHAVIOR = FAIL_CLOSED

## R5 - Calendar structure

Complete supported months retain chronological order.

Unsupported months must not be silently treated as independent observations.

Exact calendar-gap treatment for the selected confidence construction remains:

    M1_CALENDAR_GAP_TREATMENT = UNRESOLVED

## Construction boundary

This document does not select:

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

Therefore both remain unresolved:

    D1_DETERMINISTIC_HAC = CANDIDATE

    D2_FIXED_B_HAC = CANDIDATE

## Current authority

    M1_DEPENDENCE_ENVELOPE =
        E2_WEAK_SHORT_RANGE_SERIAL_DEPENDENCE

    M1_TEMPORAL_REGULARITY = R1B_MEAN_STABLE_WEAK_DEPENDENCE

    M1_FINITE_MOMENT_REQUIREMENT = R2B_FINITE_FOURTH_MOMENT

    M1_SHORT_RANGE_DEPENDENCE_CONDITION = STRONG_MIXING_SUM_ALPHA_SQRT_FINITE

    M1_MAXIMUM_DEPENDENCE_LAG = NOT_APPLICABLE_UNDER_STRONG_MIXING_ENVELOPE

    M1_LONG_RUN_VARIANCE_REQUIREMENT = UNRESOLVED

    M1_DEGENERATE_VARIANCE_BEHAVIOR = FAIL_CLOSED

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

    M1_CONFIDENCE_LEVEL = UNRESOLVED

    P3_NUMERICAL_RISK_BUDGET_LIMIT = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED
