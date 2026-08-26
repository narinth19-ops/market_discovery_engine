# Generation-2D M1 D1 G6 Skewed Finite-Fourth-Moment Decision Surface

## Status

DESIGN DECISION SURFACE - G6 DISTRIBUTION AND SHAPE PARAMETERS UNRESOLVED

G6 is a mandatory synthetic-validation generator family.

Its scientific purpose is to test D1 finite-horizon coverage under skewed
non-Gaussian month-level observations while preserving finite fourth moments.

This document does not select a distribution.

It does not select a skewness parameter.

It does not authorize synthetic execution.

## Scientific objective

G6 must isolate skewness while preserving:

- centered observations;
- unit variance under the frozen scale normalization;
- finite fourth moment;
- prospectively frozen shape parameters;
- no Generation-2C fitting;
- no future P3 fitting;
- no result-dependent refinement.

## Candidate generator forms

### S1 - Standardized shifted-exponential construction

    G6_FORM_S1_STANDARDIZED_SHIFTED_EXPONENTIAL = PRIMARY_CANONICAL_SKEWED_LAW

Generic construction:

    Y ~ Exponential(1)

    X =
        (Y - E[Y]) / sqrt(Var[Y])

Properties:

- positively skewed;
- exact moments available;
- finite moments of all orders;
- deterministic and low-dimensional;
- no fitted shape parameter required for the baseline skewed case.

Strengths:

- very small authority surface;
- strong nonzero skewness;
- exact centering and scaling;
- cleanly distinct from G7 heavy-tail stress.

Limitation:

- only one intrinsic skewness level unless transformed further.

### S2 - Standardized Gamma family

    G6_FORM_S2_STANDARDIZED_GAMMA = SECONDARY_MULTI_LEVEL_SENSITIVITY

A Gamma shape parameter controls skewness.

Strength:

- provides multiple deterministic skewness levels.

Weakness:

- introduces an additional shape parameter;
- larger design surface than S1.

### S3 - Standardized skew-normal family

    G6_FORM_S3_STANDARDIZED_SKEW_NORMAL = SECONDARY_CANDIDATE

Strength:

- explicit skewness control.

Weakness:

- requires a separate skew parameter and exact standardization authority;
- larger numerical surface than S1/S2.

### S4 - Market-fitted skew distribution

    G6_FORM_S4_MARKET_FITTED = PROHIBITED

### S5 - Result-dependent skew selection

    G6_FORM_S5_RESULT_DEPENDENT = PROHIBITED

## Scientific ordering

Current scientific ordering:

    S1 = STRONGEST_BASELINE_PRIMARY_CANDIDATE

    S2 = STRONG_PRIMARY_CANDIDATE_IF_MULTI_LEVEL_SKEWNESS_REQUIRED

    S3 = SECONDARY_CANDIDATE

    S4 = PROHIBITED

    S5 = PROHIBITED

Reason:

S1 supplies an exact, deterministic, strongly skewed finite-fourth-moment
baseline with no extra shape tuning.

S2 is preferable only if the primary G6 architecture requires more than one
skewness level.

No generator form is selected by this document.

## Skewness-level architecture

The eventual primary G6 design must decide whether one canonical skewed law is
sufficient or whether multiple skewness levels are required.

Candidate architecture:

    G6_SKEWNESS_LEVEL_ARCHITECTURE = K1_SINGLE_CANONICAL_SKEWED_LAW

Possible classes:

    K1_SINGLE_CANONICAL_SKEWED_LAW = PRIMARY_ARCHITECTURE

    K2_MULTI_LEVEL_SKEWNESS_GRID = SECONDARY_SENSITIVITY_ARCHITECTURE

No class is selected.

## Sign of skewness

Positive and negative skewness are scientifically distinct.

Candidate choices:

    G6_POSITIVE_SKEW = REQUIRED_PRIMARY_CELL

    G6_NEGATIVE_SKEW = REQUIRED_PRIMARY_CELL

Whether both signs are mandatory primary cells remains unresolved.

## Scale normalization

Primary requirement:

    G6_MEAN_NORMALIZATION = ZERO

    G6_VARIANCE_NORMALIZATION = UNIT

The exact transformed distribution must satisfy these identities by
construction.

## Current disposition

    G6_GENERATOR_FORM = S1_STANDARDIZED_SHIFTED_EXPONENTIAL

    G6_FORM_S1_STANDARDIZED_SHIFTED_EXPONENTIAL = PRIMARY_CANONICAL_SKEWED_LAW

    G6_FORM_S2_STANDARDIZED_GAMMA = SECONDARY_MULTI_LEVEL_SENSITIVITY

    G6_FORM_S3_STANDARDIZED_SKEW_NORMAL = SECONDARY_CANDIDATE

    G6_FORM_S4_MARKET_FITTED = PROHIBITED

    G6_FORM_S5_RESULT_DEPENDENT = PROHIBITED

    G6_SKEWNESS_LEVEL_ARCHITECTURE = K1_SINGLE_CANONICAL_SKEWED_LAW

    K1_SINGLE_CANONICAL_SKEWED_LAW = PRIMARY_ARCHITECTURE

    K2_MULTI_LEVEL_SKEWNESS_GRID = SECONDARY_SENSITIVITY_ARCHITECTURE

    G6_POSITIVE_SKEW = REQUIRED_PRIMARY_CELL

    G6_NEGATIVE_SKEW = REQUIRED_PRIMARY_CELL

    G6_MEAN_NORMALIZATION = ZERO

    G6_VARIANCE_NORMALIZATION = UNIT

    G6_SKEWNESS_PARAMETER = NOT_APPLICABLE_FOR_CANONICAL_SHIFTED_EXPONENTIAL

    G6_FOURTH_MOMENT = Decimal("9")

    G6_SKEW_SIGN_ARCHITECTURE =
        MATCHED_POSITIVE_AND_NEGATIVE_REFLECTION

    G6_POSITIVE_CONSTRUCTION =
        X_positive = Y - Decimal("1")

    G6_NEGATIVE_CONSTRUCTION =
        X_negative = -X_positive

    G6_BASE_DISTRIBUTION =
        Y ~ EXPONENTIAL_RATE_ONE

    G6_EXACT_MEAN =
        Decimal("0")

    G6_EXACT_VARIANCE =
        Decimal("1")

    G6_POSITIVE_SKEWNESS =
        Decimal("2")

    G6_NEGATIVE_SKEWNESS =
        Decimal("-2")

    G6_EXACT_FOURTH_CENTRAL_MOMENT =
        Decimal("9")

    G6_MOMENT_AUTHORITY =
        EXACT_ANALYTICAL_MOMENTS

    D1_SYNTHETIC_PARAMETER_GRID = UNRESOLVED

    D1_SYNTHETIC_GRID_CARDINALITY = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    M1_CONFIDENCE_LEVEL = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No G6 distribution is selected.

No simulation is authorized.
