# Generation-2D M1 HAC Bandwidth and Reference-Law Decision Surface

## Status

DESIGN DECISION SURFACE - METHOD AUTHORITY NOT YET SELECTED

This document separates the frozen scientific dependence envelope from the
estimator-specific bandwidth and reference-law decisions required by D1 or D2.

It does not select D1 or D2.

It does not authorize calibration execution.

It does not authorize Generation-2D evaluation.

## Frozen upstream scientific envelope

The governing M1 dependence assumptions are:

    M1_DEPENDENCE_ENVELOPE =
        E2_WEAK_SHORT_RANGE_SERIAL_DEPENDENCE

    M1_TEMPORAL_REGULARITY =
        R1B_MEAN_STABLE_WEAK_DEPENDENCE

    M1_FINITE_MOMENT_REQUIREMENT =
        R2B_FINITE_FOURTH_MOMENT

    M1_SHORT_RANGE_DEPENDENCE_CONDITION =
        STRONG_MIXING_SUM_ALPHA_SQRT_FINITE

    M1_MAXIMUM_DEPENDENCE_LAG =
        NOT_APPLICABLE_UNDER_STRONG_MIXING_ENVELOPE

The scientific dependence model therefore does not contain a finite maximum
serial-dependence lag.

Any HAC lag or bandwidth is an estimator construction parameter and must not be
misrepresented as the maximum lag of the underlying scientific process.

## D1 estimator surface

D1 is deterministic small-b HAC.

Before D1 may be selected, Generation-2D must freeze:

    D1_KERNEL = UNRESOLVED

    D1_BANDWIDTH_RULE = UNRESOLVED

    D1_REFERENCE_LAW = UNRESOLVED

    D1_ONE_SIDED_UPPER_BOUND_CONSTRUCTION = UNRESOLVED

The bandwidth rule must be deterministic and prospectively frozen.

It must not be selected from:

- observed calibration autocorrelation;
- observed threshold estimates;
- observed upper-bound tightness;
- retained-trade performance;
- whichever bandwidth gives the preferred P3 threshold.

A deterministic bandwidth does not by itself establish valid finite-horizon
coverage.

D1 requires Generation-2D-specific validation under the frozen M1 dependence
envelope.

## D2 estimator surface

D2 is fixed-b HAC.

Before D2 may be selected, Generation-2D must freeze:

    D2_KERNEL = UNRESOLVED

    D2_FIXED_B_VALUE = UNRESOLVED

    D2_REFERENCE_LAW = UNRESOLVED

    D2_REFERENCE_LAW_NUMERICAL_AUTHORITY = UNRESOLVED

    D2_ONE_SIDED_UPPER_BOUND_CONSTRUCTION = UNRESOLVED

The fixed-b parameter must be frozen prospectively.

It must not be chosen because it yields:

- a tighter confidence bound;
- a larger admissible P3 threshold;
- a shorter required calibration horizon;
- better retained historical performance.

The nonstandard reference law must receive independent numerical and scientific
validation before D2 may become decision-bearing.

## Transfer boundary from D37

Prior D37 work may provide design evidence concerning:

- Bartlett HAC construction;
- deterministic bandwidth rules;
- fixed-b reference laws;
- finite-horizon coverage failure;
- numerical certification requirements.

It does not automatically authorize for Generation-2D:

- D37's bandwidth;
- D37's fixed-b value;
- D37's reference law;
- D37's calibration result;
- D37's method disposition.

Generation-2D must validate its own one-sided M1 capacity-exceedance upper-bound
construction.

## Required adjudication criteria

D1 and D2 must eventually be compared using prospectively frozen criteria:

1. one-sided coverage validity;
2. validity under the frozen E2/R1B/R2B envelope;
3. finite-horizon behavior;
4. deterministic reproducibility;
5. numerical certification burden;
6. sensitivity to estimator tuning;
7. failure behavior under degenerate or near-degenerate variance.

Implementation simplicity alone must not decide the method.

Bound tightness alone must not decide the method.

## Current disposition

At this boundary:

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

    D1_KERNEL = UNRESOLVED

    D1_BANDWIDTH_RULE = UNRESOLVED

    D1_REFERENCE_LAW = UNRESOLVED

    D2_KERNEL = UNRESOLVED

    D2_FIXED_B_VALUE = UNRESOLVED

    D2_REFERENCE_LAW = UNRESOLVED

    M1_CONFIDENCE_LEVEL = UNRESOLVED

    P3_NUMERICAL_RISK_BUDGET_LIMIT = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No estimator bandwidth is selected.

No fixed-b value is selected.

No reference law is selected.

No confidence level is selected.

No numerical P3 threshold is selected.

No calibration or evaluation execution is authorized.
