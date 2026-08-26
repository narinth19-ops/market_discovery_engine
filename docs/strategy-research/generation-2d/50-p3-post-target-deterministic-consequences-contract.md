# Generation-2D P3 Post-Target Deterministic Consequences Contract

## Status

TARGET-DEPENDENT DESIGN CONSEQUENCES FROZEN - EXECUTION CLOSED

This contract records only consequences that follow deterministically from the
project-owner target `Decimal("0.01")` and the previously frozen M1/D1
architecture. It introduces no new risk tolerance, evidence cutoff, candidate
search, or execution authority.

## Primary M1 acceptance inequality

The frozen scientific objects are:

    P3_CALIBRATION_TARGET_VALUE = Decimal("0.01")

    M1_CONFIDENCE_LEVEL = Decimal("0.99")

    M1_CONFIDENCE_DIRECTION = ONE_SIDED_UPPER

For a prospectively authorized fixed candidate limit `L`, let:

    U_0.99(p_L) =
        frozen D1 one-sided upper confidence bound on the true exceedance rate

The necessary primary statistical acceptance condition is:

    P3_M1_CANDIDATE_ACCEPTANCE_CONDITION =
        U_0.99(p_L) <= Decimal("0.01")

Equality of the upper bound and target passes this inequality. This convention
is distinct from the underlying demand event, where `D_t == L` is
non-exceedance.

    P3_M1_UPPER_BOUND_TARGET_EQUALITY_DISPOSITION =
        SATISFIES_PRIMARY_STATISTICAL_GATE

The point estimate alone is insufficient:

    OBSERVED_CAPACITY_EXCEEDANCE_RATE_LESS_THAN_OR_EQUAL_TO_TARGET =
        INSUFFICIENT_WITHOUT_AUTHORIZED_UPPER_BOUND

    POINT_ESTIMATE_ONLY_ACCEPTANCE = PROHIBITED

If the upper bound is nonfinite, unavailable, unsupported, or issued from an
invalid/nonpositive long-run variance state, the candidate must not pass.

## Precision consequence

The selected primary precision architecture is the one-sided upper-bound
criterion itself. No additional numerical interval-width tolerance can be
derived from `tau`.

    M1_PRIMARY_PRECISION_CRITERION =
        ONE_SIDED_UPPER_BOUND_MUST_NOT_EXCEED_TARGET

    M1_SEPARATE_PRIMARY_INTERVAL_WIDTH_TOLERANCE =
        NOT_DERIVED_FROM_P3_TARGET

    M1_RESULT_DEPENDENT_PRECISION_RELAXATION =
        PROHIBITED

An interval-width diagnostic may not create an alternative acceptance route.

## Exact temporal-support consequence

The frozen D1 construction requires the exact chronological lattice:

    CALIBRATION_MONTH_COUNT = 36

    D1_REQUIRED_COMPLETE_MONTH_LATTICE_LENGTH = 36

Therefore every month admitted to the D1 primary lattice must be a supported
complete UTC calendar month, and all 36 lattice positions are required:

    CALIBRATION_MINIMUM_SUPPORTED_MONTHS_FOR_PRIMARY_D1 = 36

    D1_SUPPORTED_MONTH_LATTICE_RULE =
        EXACTLY_36_CHRONOLOGICAL_SUPPORTED_COMPLETE_UTC_MONTHS

    D1_DROPPED_OR_UNSUPPORTED_MONTH_REPAIR = PROHIBITED

    D1_FEWER_THAN_36_SUPPORTED_COMPLETE_MONTHS = NO_THRESHOLD

The horizon must not be extended to replace an unsupported month, compressed
by removing it, or repaired by inserting an imputed month.

This does not determine a minimum eligible exposure-minute count or per-month
exposure-minute count:

    CALIBRATION_MINIMUM_ELIGIBLE_EXPOSURE_MINUTES = UNRESOLVED

    CALIBRATION_MINIMUM_EXPOSURE_MINUTES_PER_SUPPORTED_MONTH = UNRESOLVED

Those quantities require separate support/precision authority and cannot be
derived merely from `tau = Decimal("0.01")`.

## NO_THRESHOLD semantics

The following states necessarily produce no calibrated P3 limit:

    NO_AUTHORIZED_CANDIDATE_SATISFIES_PRIMARY_STATISTICAL_GATE = NO_THRESHOLD

    INVALID_OR_NONFINITE_REQUIRED_DEMAND = NO_THRESHOLD_FAIL_CLOSED

    INVALID_OR_NONPOSITIVE_D1_LONG_RUN_VARIANCE = NO_THRESHOLD_FAIL_CLOSED

    FEWER_THAN_36_SUPPORTED_COMPLETE_MONTHS = NO_THRESHOLD

    INSUFFICIENT_FROZEN_EXPOSURE_MINUTE_SUPPORT = NO_THRESHOLD

`NO_THRESHOLD` must not trigger target relaxation, confidence reduction,
horizon extension, evidence substitution, or reuse of Generation-2C evidence.

## Candidate-selection boundary

The inequality `U_0.99(p_L) <= Decimal("0.01")` is a necessary gate, not a
complete candidate-limit selection contract.

The following remain unresolved:

    P3_CANDIDATE_LIMIT_DOMAIN = UNRESOLVED

    P3_CANDIDATE_LIMIT_ORDERING_AND_TIE_BREAKING = UNRESOLVED

    P3_CANDIDATE_LIMIT_SEARCH_RULE = UNRESOLVED

    P3_CANDIDATE_LIMIT_SELECTION_MULTIPLICITY = UNRESOLVED

    P3_FALSE_SAFE_ERROR_TOLERANCE = UNRESOLVED_SEPARATE_AUTHORITY

No candidate grid, optimization, percentile rule, minimum-passing search, or
post-hoc threshold modification is authorized.

## Evidence-population boundary

Operationalizing the 36-month lattice still requires a prospectively frozen
future evidence regime:

    CALIBRATION_ELIGIBILITY_CUTOFF = UNRESOLVED

    FUTURE_CALIBRATION_POPULATION = UNRESOLVED

    CALIBRATION_CUSTODY_RULE = UNRESOLVED

The target value does not determine a cutoff date, data source, custody state,
or calibration-to-evaluation transition.

## Artifact requirements derivable now

Any future target-dependent calibration artifact must bind at minimum:

- `P3_CALIBRATION_TARGET_VALUE = Decimal("0.01")`;
- target authority and semantic-contract identity;
- eligibility cutoff and governed calibration-population identity;
- exact 36-month supported lattice identity;
- eligible exposure-minute count and support disposition;
- candidate-limit domain and selection-rule identity;
- M1 confidence level and D1 critical-value artifact identity;
- each candidate's point estimate, upper bound, and gate disposition;
- selected limit or explicit `NO_THRESHOLD`;
- false-safe/multiplicity authority identity;
- canonical artifact identity and provenance.

This schema inventory does not authorize materialization or execution.

## Current authority state

    P3_CALIBRATION_TARGET_VALUE = Decimal("0.01")

    P3_CALIBRATION_TARGET_AUTHORITY =
        EXPLICIT_PORTFOLIO_RISK_GOVERNANCE_POLICY

    P3_M1_CANDIDATE_ACCEPTANCE_CONDITION =
        U_0.99(p_L) <= Decimal("0.01")

    CALIBRATION_MINIMUM_SUPPORTED_MONTHS_FOR_PRIMARY_D1 = 36

    CALIBRATION_ELIGIBILITY_CUTOFF = UNRESOLVED

    P3_FALSE_SAFE_ERROR_TOLERANCE = UNRESOLVED_SEPARATE_AUTHORITY

    P3_NUMERICAL_RISK_BUDGET_LIMIT = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No calibration or evaluation evidence is consumed. No numerical P3 capacity
limit is selected.
