# Generation-2D P3 Risk-Target Governance Adoption

## Status

PROJECT-OWNER PORTFOLIO-RISK GOVERNANCE AUTHORITY - ADOPTED PROSPECTIVELY

This decision supplies the external governance authority required by the
previously frozen P3 target-semantics contract. It selects the maximum tolerated
true capacity-exceedance rate before any future P3 calibration or Generation-2D
evaluation evidence is consumed.

It does not select the numerical P3 capacity limit `L`, authorize calibration,
authorize evaluation, or modify any target-independent D1 authority.

## Adopted primary target

    P3_CALIBRATION_TARGET_VALUE =
        Decimal("0.01")

    P3_CALIBRATION_TARGET_AUTHORITY =
        EXPLICIT_PORTFOLIO_RISK_GOVERNANCE_POLICY

    P3_CALIBRATION_TARGET_AUTHORITY_OWNER =
        PROJECT_OWNER

    P3_CALIBRATION_TARGET_AUTHORITY_TIMING =
        PROSPECTIVE_BEFORE_CALIBRATION_EVIDENCE

    P3_CALIBRATION_TARGET_ROLE =
        HARD_MAXIMUM_TRUE_EXCEEDANCE_RATE

    P3_CALIBRATION_TARGET_UNIT =
        ONE_CANONICAL_ELIGIBLE_EXPOSURE_MINUTE

    P3_CALIBRATION_TARGET_RESULT_DEPENDENCE =
        PROHIBITED

For candidate aggregate capacity limit `L`, the adopted proposition is:

    P(
        simultaneous_full_atr_risk_fraction_t > L
        |
        t belongs to the governed eligible future exposure-minute population
    )
    <= Decimal("0.01")

Threshold equality remains non-exceedance.

## Governed population preservation

The target population remains:

    P3_CALIBRATION_TARGET_POPULATION =
        CANONICAL_ELIGIBLE_EXPOSURE_MINUTES_IN_SUPPORTED_COMPLETE_UTC_MONTHS
        UNDER_THE_PROSPECTIVELY_FROZEN_FUTURE_P3_REGIME

The estimand remains exposure-minute weighted. Complete UTC calendar months
remain the temporal support and dependence unit. The frozen 36-month D1
architecture is unchanged.

    CALIBRATION_ELIGIBILITY_CUTOFF = UNRESOLVED

No date, evidence population, or custody boundary is selected here.

## Authority independence

The value `Decimal("0.01")` is selected by explicit project-owner portfolio-risk
governance. It is not mathematically or empirically derived from:

- `M1_CONFIDENCE_LEVEL = Decimal("0.99")`;
- the numerical complement of that confidence level;
- D1 synthetic Monte Carlo alpha;
- Generation-2C evidence;
- Generation-2D synthetic calibration or validation;
- a desired capacity limit;
- trade retention, profitability, or drawdown;
- sample support or attainable precision;
- a desire to complete Generation-2D.

Therefore:

    P3_TARGET_AND_M1_CONFIDENCE_NUMERICAL_COMPLEMENT =
        COINCIDENTAL_WITH_NO_AUTHORITY

    P3_TARGET_DERIVATION_FROM_M1_CONFIDENCE =
        PROHIBITED

## Secondary target disposition

    P3_CONSERVATIVE_SECONDARY_TARGET_CANDIDATE =
        Decimal("0.005")

    P3_CONSERVATIVE_SECONDARY_TARGET_STATUS =
        DOCUMENTED_NON_PRIMARY_GOVERNANCE_CANDIDATE_ONLY

    P3_CONSERVATIVE_SECONDARY_TARGET_PRIMARY_ACCEPTANCE_ROLE =
        PROHIBITED

    P3_CONSERVATIVE_SECONDARY_TARGET_PRODUCTION_LIMIT_SELECTION_ROUTE =
        PROHIBITED

The secondary candidate creates no second calibration acceptance rule and no
alternative route to selecting the production P3 limit. Any future sensitivity
role requires separate prospective authority before evidence is inspected.

## Probability-object separation

    P3_OPERATIONAL_TRUE_EXCEEDANCE_TOLERANCE =
        Decimal("0.01")

    M1_INFERENTIAL_CONFIDENCE_LEVEL =
        Decimal("0.99")

    D1_SYNTHETIC_MC_FAMILY_ALPHA =
        Decimal("0.05")

    P3_FALSE_SAFE_ERROR_TOLERANCE =
        UNRESOLVED_SEPARATE_AUTHORITY

These four quantities have different scientific roles. None may be substituted
for another.

## Dependency state after adoption

The external target-authority prerequisite is now satisfied. The following
remain separately unresolved and must be adjudicated in dependency order:

    CALIBRATION_ELIGIBILITY_CUTOFF = UNRESOLVED

    FUTURE_CALIBRATION_POPULATION = UNRESOLVED

    TARGET_DEPENDENT_SUPPORT_AUTHORITY = UNRESOLVED

    TARGET_DEPENDENT_PRECISION_AND_DECISION_RULE = UNRESOLVED

    CANDIDATE_LIMIT_SELECTION_MULTIPLICITY = UNRESOLVED

    P3_FALSE_SAFE_ERROR_TOLERANCE = UNRESOLVED_SEPARATE_AUTHORITY

    P3_NUMERICAL_RISK_BUDGET_LIMIT = UNRESOLVED

Resolving the target does not resolve these authorities automatically.

## Execution guards

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

    FULL_D1_SYNTHETIC_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    FULL_D1_SYNTHETIC_VALIDATION_EXECUTION = NOT_AUTHORIZED

No future evidence may be consumed and no
`results/strategy_research/generation_2d` artifact may be created under this
governance-adoption authority.
