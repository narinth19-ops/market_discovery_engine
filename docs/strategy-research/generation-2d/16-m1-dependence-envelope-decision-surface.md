# Generation-2D M1 Dependence Envelope Decision Surface

## Status

DESIGN DECISION SURFACE - PRE-CALIBRATION

This document defines the scientific decision surface for the dependence,
moment, heterogeneity, and degeneracy conditions under which the Generation-2D
M1 one-sided exceedance-rate confidence method must later be validated.

It does not select D1 or D2.

It does not select a confidence level.

It does not authorize calibration execution.

It does not authorize Generation-2D evaluation.

## Scientific object

The M1 calibration metric is derived from complete calendar-month evidence.

Minute-level IID assumptions are prohibited.

The selected confidence construction must therefore remain valid under a
prospectively frozen month-level dependence envelope.

## Required envelope dimensions

The dependence envelope must explicitly address:

- serial dependence across complete calendar months;
- heteroskedasticity across months;
- unequal exposure-minute counts across months;
- calendar gaps or unsupported months;
- finite-sample horizon effects;
- near-degenerate variation;
- exactly degenerate variation;
- structural instability outside the admissible envelope;
- required finite-moment conditions.

## Candidate dependence classes

### E1 - Month-level independence

Complete supported months are treated as independent stochastic units.

Status:

    CANDIDATE_BUT_NOT_CURRENTLY_JUSTIFIED

Independence must not be assumed merely because observations are aggregated by
calendar month.

### E2 - Weak short-range serial dependence

Supported monthly evidence may exhibit weak short-range serial dependence under
prospectively frozen regularity and moment conditions.

Status:

    CANDIDATE

This class is compatible in principle with HAC-style constructions.

Its exact dependence condition remains unresolved.

### E3 - Bounded finite-order dependence

Monthly dependence is restricted to a prospectively fixed finite lag or
finite-order dependence class.

Status:

    CANDIDATE

Any lag bound must be externally justified or frozen before calibration data
inspection.

It must not be selected from observed autocorrelation.

### E4 - Broad stationary weak dependence

Monthly evidence is allowed to follow a broader stationary weak-dependence
class.

Status:

    CANDIDATE

This provides wider scientific coverage but may require stronger asymptotic or
finite-sample validation.

### E5 - Arbitrary serial dependence

No restriction is imposed on month-level serial dependence.

Status:

    NOT_CURRENTLY_SUPPORTED

Neither D1 nor D2 automatically guarantees valid inference under unrestricted
dependence.

## Heteroskedasticity

The primary envelope must not require equal month-level variance unless such an
assumption is independently justified.

Therefore:

    MONTH_LEVEL_HOMOSKEDASTICITY_REQUIRED = NO

A selected method must tolerate prospectively admitted heteroskedasticity or
fail closed outside its validated envelope.

## Moment conditions

The exact finite-moment requirement remains:

    M1_FINITE_MOMENT_REQUIREMENT = UNRESOLVED

Candidate conditions may include finite second moment or stronger finite fourth
moment requirements where necessary for the selected confidence construction.

The requirement must be selected from method validity, not from observed
Generation-2D outcomes.

## Unsupported calendar months

Unsupported calendar months must retain their temporal position.

They must not be silently converted into independent zero-valued stochastic
observations.

The exact treatment of unsupported months in the confidence construction
remains:

    M1_UNSUPPORTED_MONTH_TREATMENT = UNRESOLVED

## Near-degenerate behavior

The validation envelope must explicitly include near-degenerate monthly
evidence.

A method must not obtain favorable confidence bounds merely because estimated
long-run variance collapses numerically.

Therefore:

    NEAR_DEGENERATE_VALIDATION = REQUIRED

## Exact degeneracy

Exactly constant or otherwise zero-variation evidence must fail closed unless
the selected method has a prospectively justified exact treatment.

Therefore:

    EXACT_DEGENERACY_FAIL_CLOSED = REQUIRED

No favorable P3 threshold may be issued from an invalid or undefined
uncertainty calculation.

## Structural instability

Structural breaks or dependence materially outside the frozen envelope must not
be silently absorbed into a favorable calibration result.

The later validation contract must define diagnostic or invalidation behavior.

Therefore:

    OUT_OF_ENVELOPE_BEHAVIOR = FAIL_CLOSED_OR_INVALID

The exact diagnostic rule remains unresolved.

## Anti-adaptation rule

The dependence envelope must be frozen before calibration evidence is
inspected.

Generation-2D must not choose:

- dependence class;
- maximum lag;
- HAC bandwidth;
- block length;
- moment requirement;
- gap treatment;
- degeneracy treatment;

because those choices produce a preferable numerical P3 threshold.

## Relationship to D1 and D2

D1 and D2 remain unresolved candidates.

The dependence envelope must be frozen before final D1/D2 selection because
method validity is conditional on the stochastic class it is intended to
cover.

Therefore:

    D1_DETERMINISTIC_HAC = CANDIDATE

    D2_FIXED_B_HAC = CANDIDATE

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

## Current decision surface

At this boundary:

    M1_DEPENDENCE_ENVELOPE =
        WEAK_SHORT_RANGE_SERIAL_DEPENDENCE

    M1_SERIAL_DEPENDENCE_CLASS =
        E2_WEAK_SHORT_RANGE_SERIAL_DEPENDENCE

    M1_MAXIMUM_DEPENDENCE_LAG = UNRESOLVED

    M1_FINITE_MOMENT_REQUIREMENT = UNRESOLVED

    M1_UNSUPPORTED_MONTH_TREATMENT = UNRESOLVED

    MONTH_LEVEL_HOMOSKEDASTICITY_REQUIRED = NO

    NEAR_DEGENERATE_VALIDATION = REQUIRED

    EXACT_DEGENERACY_FAIL_CLOSED = REQUIRED

    OUT_OF_ENVELOPE_BEHAVIOR = FAIL_CLOSED_OR_INVALID

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

    M1_CONFIDENCE_LEVEL = UNRESOLVED

    P3_NUMERICAL_RISK_BUDGET_LIMIT = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No D1/D2 construction is selected.

No lag or bandwidth is selected.

No confidence level is selected.

No numerical P3 threshold is selected.

No calibration data are authorized for consumption.

## Dependence-class adjudication

The primary Generation-2D M1 dependence envelope is:

    E2_WEAK_SHORT_RANGE_SERIAL_DEPENDENCE

This selection permits scientifically plausible month-to-month serial
dependence without assuming month-level independence and without imposing a
prospectively unjustified finite maximum dependence lag.

E1 is not selected because complete-month aggregation does not establish
independence.

E3 is not selected because a finite dependence order would require an
independently justified maximum lag that is not currently available.

E4 remains broader than required for the primary scientific question.

E5 remains unsupported.

This adjudication does not yet freeze:

- the exact weak-dependence regularity condition;
- a mixing-rate family;
- a maximum dependence lag;
- the finite-moment requirement;
- the long-run-variance condition;
- D1 versus D2;
- the confidence level.

Therefore:

    M1_MAXIMUM_DEPENDENCE_LAG = UNRESOLVED

    M1_FINITE_MOMENT_REQUIREMENT = UNRESOLVED

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

    M1_CONFIDENCE_LEVEL = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED
