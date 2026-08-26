# Generation-2D P3 Calibration Target Semantics Contract

## Status

SEMANTIC AUTHORITY FROZEN - NUMERICAL TARGET UNRESOLVED

This contract freezes the proposition governed by
`P3_CALIBRATION_TARGET_VALUE`. It does not choose its numerical value, consume
calibration evidence, or authorize calibration or evaluation.

No Generation-2C outcome, synthetic result, inferential confidence level, Monte
Carlo error budget, performance metric, or conventional-looking constant may
determine the target.

## Target estimand and proposition

For candidate aggregate capacity limit `L` and canonical eligible exposure
minute `t`, define:

    D_t = simultaneous_full_atr_risk_fraction_t

    E_t(L) = 1{D_t > L}

The true target estimand is:

    p_L = P(
        D_t > L
        |
        t belongs to the governed eligible exposure-minute population
    )

The operational proposition is:

    p_L <= tau

where:

    tau = P3_CALIBRATION_TARGET_VALUE

and `tau` remains unresolved pending external operational or scientific
risk-tolerance authority.

Therefore:

    P3_CALIBRATION_TARGET_INTERPRETATION =
        MAXIMUM_TOLERATED_TRUE_CAPACITY_EXCEEDANCE_RATE

The target is not an inferential confidence level, a Monte Carlo certification
probability, or a false-safe decision probability.

## Target event

    P3_CALIBRATION_TARGET_EVENT =
        SIMULTANEOUS_FULL_ATR_RISK_FRACTION_STRICTLY_EXCEEDS_CANDIDATE_LIMIT

    P3_CALIBRATION_TARGET_COMPARISON =
        STRICT_GREATER_THAN

    P3_CALIBRATION_THRESHOLD_EQUALITY_DISPOSITION =
        NON_EXCEEDANCE

Every eligible exposure minute is evaluated exactly once. Trade or strategy
multiplicity affects `D_t` only and must not increase observation weight.

## Target unit and temporal support unit

    P3_CALIBRATION_TARGET_UNIT =
        ONE_CANONICAL_ELIGIBLE_EXPOSURE_MINUTE

    P3_CALIBRATION_TEMPORAL_SUPPORT_AND_DEPENDENCE_UNIT =
        COMPLETE_UTC_CALENDAR_MONTH

The estimand remains exposure-minute weighted. Complete calendar months govern
temporal support and the frozen 36-month D1 dependence construction; they do
not redefine the estimand as month weighted.

## Target population

    P3_CALIBRATION_TARGET_POPULATION =
        CANONICAL_ELIGIBLE_EXPOSURE_MINUTES_IN_SUPPORTED_COMPLETE_UTC_MONTHS
        UNDER_THE_PROSPECTIVELY_FROZEN_FUTURE_P3_REGIME

Population eligibility must be frozen prospectively and independently of
`D_t`, `E_t(L)`, threshold outcomes, retention, profitability, drawdown, and
other portfolio outcomes.

The target population excludes:

- researcher-exposed Generation-2C evidence;
- partial boundary months;
- zero-exposure minutes;
- invalid-demand observations;
- observations selected or removed because of demand, exceedance, threshold,
  or portfolio outcomes.

The abstract estimand is frozen here, while operational population membership
remains dependent on:

    CALIBRATION_ELIGIBILITY_CUTOFF = UNRESOLVED

No eligibility date is selected by this contract.

## Evidence dispositions

    ELIGIBLE_VALID_EXPOSURE_MINUTE = INCLUDED_EXACTLY_ONCE

    THRESHOLD_EQUALITY = INCLUDED_AS_NON_EXCEEDANCE

    ZERO_EXPOSURE_MINUTE = OUTSIDE_TARGET_POPULATION

    ZERO_ELIGIBLE_EXPOSURE_MONTH = UNSUPPORTED_MONTH

    PARTIAL_CALENDAR_MONTH = UNSUPPORTED

    MISSING_OR_NONFINITE_REQUIRED_DEMAND = FAIL_CLOSED

    UNSUPPORTED_MONTH_ZERO_EXCEEDANCE_IMPUTATION = PROHIBITED

    INSUFFICIENT_CALIBRATION_SUPPORT = NO_THRESHOLD

Missing or nonfinite required demand must not be dropped, imputed, or converted
to non-exceedance evidence.

## Three distinct probability objects

### True exceedance rate

    p_L = P(D_t > L | eligible governed population)

This is controlled by the externally governed `tau`.

### Inferential uncertainty

    M1_CONFIDENCE_LEVEL = Decimal("0.99")

The one-sided upper confidence bound `U_0.99(p_L)` represents uncertainty about
`p_L`. The confidence level does not imply or numerically determine `tau`.

In particular:

    COMPLEMENT_OF_M1_CONFIDENCE_LEVEL_DOES_NOT_DETERMINE_tau

### Wrong-decision or false-safe risk

    P3_FALSE_SAFE_ERROR_OBJECT =
        PROBABILITY_CALIBRATION_ACCEPTS_A_LIMIT_WITH_TRUE_EXCEEDANCE_RATE_ABOVE_TARGET

This is an operating characteristic of the entire calibration and selection
procedure. It is separate from `tau` and remains:

    P3_FALSE_SAFE_ERROR_TOLERANCE =
        UNRESOLVED_OR_GOVERNED_SEPARATELY

The frozen D1 synthetic Monte Carlo family alpha of `0.05` is numerical method
certification authority only. It is neither `tau` nor false-safe tolerance.

## Loss asymmetry

    P3_FALSE_SAFE_ERROR =
        p_L_GREATER_THAN_tau_AND_PROCEDURE_ACCEPTS_L

    P3_FALSE_SAFE_ERROR_ROLE =
        PRIMARY_ADVERSE_ERROR

    P3_FALSE_CONSERVATIVE_ERROR =
        p_L_LESS_THAN_OR_EQUAL_TO_tau_AND_PROCEDURE_REJECTS_L

    P3_FALSE_CONSERVATIVE_ERROR_ROLE =
        SECONDARY_OPPORTUNITY_OR_EFFICIENCY_ERROR

This qualitative ordering supports the frozen one-sided upper-bound
architecture. It does not determine `tau`, a numerical loss ratio, or a
false-safe probability tolerance.

## External target authority classes

    R1_EXPLICIT_OPERATIONAL_RISK_BUDGET = PRIMARY_AUTHORITY

    R2_REGULATORY_OR_CONTRACTUAL_LIMIT = PRIMARY_AUTHORITY

    R3_APPLICABLE_EXTERNAL_SCIENTIFIC_TOLERANCE = PRIMARY_AUTHORITY

    R4_FORMALLY_APPROVED_PORTFOLIO_OR_RISK_GOVERNANCE_POLICY =
        PRIMARY_AUTHORITY

    R5_ENGINEERING_RELIABILITY_OBJECTIVE =
        SUPPLEMENTARY_AUTHORITY_ONLY_UNLESS_VALIDLY_MAPPED_TO_P3_ESTIMAND

    R6_ARBITRARY_DESIGN_CONSTANT = INSUFFICIENT

    R7_HISTORICAL_OR_SYNTHETIC_FITTED_VALUE = PROHIBITED

An external authority is applicable only when its event, unit, population, and
governed regime match or are validly mapped to the P3 estimand.

## Prohibited target-selection sources

The following must not select `tau`:

- Generation-2C p95, p99, maximum, or exceedance frequency;
- Generation-2D synthetic quantiles;
- the calibrated D1 critical value;
- `M1_CONFIDENCE_LEVEL`;
- D1 synthetic Monte Carlo alpha;
- a desired P3 numerical limit;
- desired trade retention;
- profitability or drawdown;
- attainable sample precision;
- a conventional-looking value such as `0.01`;
- a desire to complete Generation-2D.

## Dependency authority

The required order is:

    EXTERNAL_OPERATIONAL_OR_SCIENTIFIC_RISK_REQUIREMENT
        ->
    P3_CALIBRATION_TARGET_VALUE
        ->
    PROSPECTIVE_ELIGIBILITY_AND_CUSTODY_REGIME
        ->
    CALIBRATION_ELIGIBILITY_CUTOFF
        ->
    FUTURE_CALIBRATION_POPULATION
        ->
    SUPPORT_AUTHORITY
        ->
    PRECISION_AND_DECISION_RULE
        ->
    TARGET_DEPENDENT_CALIBRATION_CONTRACT
        ->
    P3_CALIBRATION_EXECUTION
        ->
    FROZEN_CALIBRATED_P3_LIMIT
        ->
    INDEPENDENT_FUTURE_EVALUATION_CONTRACT
        ->
    GENERATION_2D_EVALUATION

Documenting this dependency graph does not authorize any downstream stage.

## Current authority state

    P3_CALIBRATION_TARGET_VALUE = UNRESOLVED

    CALIBRATION_ELIGIBILITY_CUTOFF = UNRESOLVED

    P3_FALSE_SAFE_ERROR_TOLERANCE =
        UNRESOLVED_OR_GOVERNED_SEPARATELY

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No numerical target, eligibility date, P3 limit, or decision-error tolerance is
selected. No calibration or evaluation evidence is consumed.
