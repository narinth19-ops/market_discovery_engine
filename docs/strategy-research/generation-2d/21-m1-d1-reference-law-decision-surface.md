# Generation-2D M1 D1 Reference-Law Decision Surface

## Status

DESIGN DECISION SURFACE - D1 REFERENCE LAW UNRESOLVED

D1 is the deterministic small-b HAC candidate.

Its bandwidth rule class is already frozen as:

    B2_DETERMINISTIC_HORIZON_RULE

The exact bandwidth function and numerical bandwidth remain unresolved.

This document defines the reference-law decision surface only.

It does not select D1 as the primary construction.

It does not authorize calibration or evaluation.

## Scientific requirement

A deterministic HAC variance estimator does not by itself justify a
standard-normal finite-horizon reference law.

The D1 reference law must support a prospectively valid one-sided upper
confidence bound under the frozen Generation-2D dependence envelope.

## Candidate reference-law classes

### RLA - Standard normal reference

    D1_RLA_STANDARD_NORMAL = SECONDARY_CANDIDATE_IF_VALIDATED

Advantages:

- simple;
- deterministic;
- analytically available.

Requirement:

Finite-horizon one-sided coverage must be independently demonstrated under the
frozen dependence envelope.

Normal asymptotics alone are insufficient authority.

### RLB - Finite-horizon calibrated reference

    D1_RLB_FINITE_HORIZON_CALIBRATED = SELECTED_ARCHITECTURE_CLASS

A prospectively specified finite-horizon reference construction may be used if
its calibration and validation are independent of Generation-2D outcomes.

This creates additional validation authority requirements.

### RLC - Conservative analytical reference

    D1_RLC_CONSERVATIVE_ANALYTICAL = CANDIDATE_IF_JUSTIFIED

A deterministic conservative law or bound is admissible only if validity is
established for the actual D1 statistic and dependence envelope.

Conservatism alone does not establish validity.

### RLD - Result-selected reference law

    D1_RLD_RESULT_DEPENDENT_SELECTION = PROHIBITED

The reference law must not be selected after observing:

- calibration outcomes;
- coverage failures;
- resulting P3 thresholds;
- retained trades;
- portfolio performance.

## Frozen dependence envelope

The reference-law validation target is subordinate to:

    M1_TEMPORAL_REGULARITY =
        R1B_MEAN_STABLE_WEAK_DEPENDENCE

    M1_FINITE_MOMENT_REQUIREMENT =
        R2B_FINITE_FOURTH_MOMENT

    M1_SHORT_RANGE_DEPENDENCE_CONDITION =
        STRONG_MIXING_SUM_ALPHA_SQRT_FINITE

    M1_DEGENERATE_VARIANCE_BEHAVIOR =
        FAIL_CLOSED

## Current disposition

    D1_REFERENCE_LAW = RLB_FINITE_HORIZON_CALIBRATED

    D1_RLA_STANDARD_NORMAL = SECONDARY_CANDIDATE_IF_VALIDATED

    D1_RLB_FINITE_HORIZON_CALIBRATED = SELECTED_ARCHITECTURE_CLASS

    D1_RLC_CONSERVATIVE_ANALYTICAL = CANDIDATE_IF_JUSTIFIED

    D1_RLD_RESULT_DEPENDENT_SELECTION = PROHIBITED

    D1_BANDWIDTH_RULE =
        B2_DETERMINISTIC_HORIZON_RULE

    D1_BANDWIDTH_VALUE = UNRESOLVED

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

    M1_CONFIDENCE_LEVEL = UNRESOLVED

    P3_NUMERICAL_RISK_BUDGET_LIMIT = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No reference law is selected.

No numerical bandwidth is selected.

No confidence level is selected.

No calibration or evaluation execution is authorized.
