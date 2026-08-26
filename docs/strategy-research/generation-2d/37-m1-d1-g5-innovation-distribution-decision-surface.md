# Generation-2D M1 D1 G5 Innovation-Distribution Decision Surface

## Status

DESIGN DECISION SURFACE - G5 INNOVATION DISTRIBUTION UNRESOLVED

The primary G5 generator form is:

    V1_GARCH11

The persistence-definition surface currently identifies:

    P1_ALPHA_PLUS_BETA

as the strongest primary candidate.

The finite-fourth-moment admissibility boundary cannot be frozen until the
innovation distribution is frozen.

This document does not select numerical alpha, beta, or persistence values.

It does not authorize synthetic execution.

## Scientific requirement

The primary G5 innovation law must:

- be centered;
- have unit variance under the frozen normalization;
- have finite fourth moment;
- permit an explicit GARCH fourth-moment admissibility condition;
- be independent of Generation-2C and future P3 evidence;
- be deterministic and reproducible under frozen seed authority.

## Candidate innovation laws

### I1 - Standard Gaussian innovations

    G5_INNOVATION_I1_STANDARD_GAUSSIAN = PRIMARY_INNOVATION_LAW

Define:

    epsilon_t ~ N(0, 1)

Properties:

    E[epsilon_t] = 0

    E[epsilon_t^2] = 1

    E[epsilon_t^4] = 3

Strengths:

- exact and simple fourth moment;
- low implementation and numerical burden;
- isolates volatility clustering from innovation skewness or heavy tails;
- leaves G6 and G7 to exercise non-Gaussian distributional stress separately.

For this law, the GARCH(1,1) finite-fourth-moment condition is:

    3 * alpha^2
    + 2 * alpha * beta
    + beta^2
    < 1

### I2 - Standardized Student-t innovations

    G5_INNOVATION_I2_STANDARDIZED_STUDENT_T = DEFERRED_TO_G7

Strength:

- exercises heavier-tailed innovations while retaining finite fourth moments
  when degrees of freedom exceed four.

Weakness:

- introduces an additional tail parameter;
- materially overlaps the mandatory G7 heavy-tailed finite-fourth-moment family;
- changes the applicable fourth-moment boundary.

### I3 - Standardized skewed innovations

    G5_INNOVATION_I3_STANDARDIZED_SKEWED = DEFERRED_TO_G6

Strength:

- can exercise asymmetry.

Weakness:

- introduces additional skew parameter authority;
- overlaps mandatory G6 skewed finite-fourth-moment validation.

### I4 - Market-fitted innovation law

    G5_INNOVATION_I4_MARKET_FITTED = PROHIBITED

### I5 - Result-dependent innovation selection

    G5_INNOVATION_I5_RESULT_DEPENDENT = PROHIBITED

## Scientific ordering

Current scientific ordering:

    I1 = STRONGEST_PRIMARY_CANDIDATE

    I2 = DEFERRED_TO_G7_PRIMARY_STRESS_FAMILY

    I3 = DEFERRED_TO_G6_PRIMARY_STRESS_FAMILY

    I4 = PROHIBITED

    I5 = PROHIBITED

Reason:

G5 should isolate persistent stochastic conditional variance.

Non-Gaussian skewness and heavy tails already have dedicated mandatory
generator families.

Using Gaussian innovations for primary G5 therefore minimizes confounding
between distinct validation dimensions.

No innovation distribution is selected by this document.

## Fourth-moment authority consequence

If I1 is later frozen, then:

    G5_INNOVATION_FOURTH_MOMENT =
        Decimal("3")

and:

    G5_FOURTH_MOMENT_CONDITION =
        3 * alpha^2 + 2 * alpha * beta + beta^2 < 1

may become authoritative.

Until then:

    G5_FOURTH_MOMENT_CONDITION =
        THREE_ALPHA_SQUARED_PLUS_TWO_ALPHA_BETA_PLUS_BETA_SQUARED_LT_ONE

## Current disposition

    G5_INNOVATION_DISTRIBUTION = I1_STANDARD_GAUSSIAN

    G5_INNOVATION_I1_STANDARD_GAUSSIAN = PRIMARY_INNOVATION_LAW

    G5_INNOVATION_I2_STANDARDIZED_STUDENT_T = DEFERRED_TO_G7

    G5_INNOVATION_I3_STANDARDIZED_SKEWED = DEFERRED_TO_G6

    G5_INNOVATION_I4_MARKET_FITTED = PROHIBITED

    G5_INNOVATION_I5_RESULT_DEPENDENT = PROHIBITED

    G5_INNOVATION_FOURTH_MOMENT = Decimal("3")

    G5_FOURTH_MOMENT_CONDITION =
        THREE_ALPHA_SQUARED_PLUS_TWO_ALPHA_BETA_PLUS_BETA_SQUARED_LT_ONE

    G5_FOURTH_MOMENT_CONDITION_EXACT =
        Decimal("3") * alpha^2
        + Decimal("2") * alpha * beta
        + beta^2
        < Decimal("1")

    G5_FOURTH_MOMENT_CONDITION_AUTHORITY =
        AUTHORITATIVE_FOR_PRIMARY_GAUSSIAN_GARCH11

    G5_PERSISTENCE_DEFINITION = UNRESOLVED

    G5_ALPHA_BETA_ALLOCATION_RULE = UNRESOLVED

    G5_L1_PERSISTENCE = UNRESOLVED

    G5_L2_PERSISTENCE = UNRESOLVED

    G5_L3_BOUNDARY_PROXIMAL_PERSISTENCE = UNRESOLVED

    G5_VARIANCE_INITIALIZATION = UNRESOLVED

    G5_UNCONDITIONAL_VARIANCE_NORMALIZATION = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No innovation distribution is selected.

No simulation is authorized.
