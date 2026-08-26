# Generation-2D M1 Confidence-Level Adjudication

## Status

PROSPECTIVE SCIENTIFIC AUTHORITY ADJUDICATION - PASSED

This decision was made without inspecting synthetic calibration, synthetic
validation, future P3 calibration, or future Generation-2D evaluation
outcomes. It freezes the scientific one-sided M1 confidence level. It does not
authorize execution and does not materialize a critical value.

## Scientific decision object

M1 is a one-sided upper bound on adverse capacity exceedance. The primary error
is understating the true exceedance rate and falsely accepting an insufficient
capacity limit.

The scientific confidence level is distinct from:

    D1_SYNTHETIC_MC_CONFIDENCE_LEVEL = 0.95

which controls only Monte Carlo coverage-certification uncertainty across the
19 ordinary validation cells.

## Candidate levels

### L1 - 0.95 conventional one-sided confidence

This is conventional and less conservative at the frozen short horizon, but it
gives weaker protection against false capacity acceptance.

Disposition:

    NOT_SELECTED

### L2 - 0.99 high one-sided confidence

This prospectively gives stronger protection against false capacity acceptance
and matches the asymmetric consequence of understating exceedance risk. The
frozen finite-horizon synthetic calibration addresses T=36 directly instead of
assuming an asymptotic normal tail. With 100,000 calibration statistics per
ordinary cell, the empirical resolution is 0.00001 and 1,000 observations lie
at or above the 0.99 rank boundary before aggregation.

Disposition:

    SELECTED

### L3 - multiplicity-adjusted scientific confidence

Disposition:

    NOT_REQUIRED

M1 makes one primary scientific upper-bound decision. The separately frozen
Clopper-Pearson/Bonferroni rule controls numerical validation certification and
must not be folded into M1 scientific confidence.

### L4 - result-dependent level

Disposition:

    PROHIBITED

## Frozen authority

    M1_CONFIDENCE_LEVEL = Decimal("0.99")

    M1_CONFIDENCE_DIRECTION = ONE_SIDED_UPPER

    M1_PRIMARY_ADVERSE_ERROR = FALSE_CAPACITY_ACCEPTANCE

    M1_CONFIDENCE_MULTIPLICITY_ADJUSTMENT =
        NOT_REQUIRED_SINGLE_PRIMARY_DECISION

    M1_CONFIDENCE_LEVEL_RESULT_DEPENDENCE = PROHIBITED

    M1_CONFIDENCE_LEVEL_P3_OUTCOME_DEPENDENCE = PROHIBITED

## Derived calibration rank

Given:

    N_calibration = 100000

and the ceiling empirical order-statistic rule:

    rank = ceil(100000 * Decimal("0.99")) = 99000

using one-based indexing. The selected zero-based array index is:

    98999

No interpolation is permitted.

## Execution state

    D1_CRITICAL_VALUE = UNRESOLVED

    SYNTHETIC_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    SYNTHETIC_VALIDATION_EXECUTION = NOT_AUTHORIZED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED
