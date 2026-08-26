# Generation-2D M1 D1 G7 Heavy-Tailed Finite-Fourth-Moment Decision Surface

## Status

DESIGN DECISION SURFACE - G7 DISTRIBUTION AND TAIL PARAMETERS UNRESOLVED

G7 is a mandatory synthetic-validation generator family.

Its scientific purpose is to test D1 finite-horizon coverage under symmetric,
heavy-tailed, non-Gaussian month-level observations while preserving a finite
fourth moment.

This document does not select a distribution.

It does not select a tail parameter.

It does not authorize synthetic execution.

## Scientific objective

G7 must isolate tail heaviness while preserving:

- symmetry;
- mean zero;
- unit variance;
- finite fourth moment;
- prospectively frozen tail authority;
- no Generation-2C fitting;
- no future P3 fitting;
- no result-dependent refinement.

G7 must remain scientifically distinct from:

- G6 skewness;
- G5 volatility clustering.

## Candidate generator forms

### T1 - Standardized Student-t family

    G7_FORM_T1_STANDARDIZED_STUDENT_T = PRIMARY_HEAVY_TAIL_LAW

Let:

    Z ~ StudentT(nu)

with:

    nu > 4

and standardize to unit variance:

    X =
        Z * sqrt((nu - Decimal("2")) / nu)

Properties:

- symmetric;
- mean zero;
- unit variance;
- finite fourth moment for nu > 4;
- tail heaviness controlled directly by nu.

For the standardized law:

    E[X^4] =
        Decimal("3")
        * (nu - Decimal("2"))
        / (nu - Decimal("4"))

Strengths:

- direct and interpretable tail parameter;
- exact finite-fourth-moment boundary at nu > 4;
- simple symmetric stress law;
- clearly distinct from G6 skewness.

### T2 - Symmetric Gaussian mixture

    G7_FORM_T2_SYMMETRIC_GAUSSIAN_MIXTURE = SECONDARY_TAIL_SHAPE_SENSITIVITY

Strength:

- finite moments are easy to construct;
- can create heavy kurtosis.

Weakness:

- requires mixture probability and scale-ratio authority;
- tail-heaviness is less directly parameterized than Student-t.

### T3 - Symmetric generalized-error / exponential-power family

    G7_FORM_T3_GENERALIZED_ERROR = SECONDARY_CANDIDATE

Strength:

- permits smooth tail-shape control.

Weakness:

- larger normalization and special-function authority surface.

### T4 - Market-fitted heavy-tail law

    G7_FORM_T4_MARKET_FITTED = PROHIBITED

### T5 - Result-dependent tail selection

    G7_FORM_T5_RESULT_DEPENDENT = PROHIBITED

## Scientific ordering

Current scientific ordering:

    T1 = STRONGEST_PRIMARY_CANDIDATE

    T2 = SECONDARY_HEAVY_TAIL_SENSITIVITY

    T3 = SECONDARY_CANDIDATE

    T4 = PROHIBITED

    T5 = PROHIBITED

Reason:

T1 isolates symmetric heavy tails with one explicit parameter and an exact
finite-fourth-moment boundary.

No generator form is selected by this document.

## Tail-level architecture

The eventual primary G7 design must determine whether one canonical
heavy-tailed law is sufficient or whether multiple finite-fourth-moment tail
levels are required.

Candidate classes:

    G7_TAIL_LEVEL_ARCHITECTURE = H2_MULTI_LEVEL_HEAVY_TAIL_GRID

    H1_SINGLE_CANONICAL_HEAVY_TAIL = SECONDARY_MINIMAL_ARCHITECTURE

    H2_MULTI_LEVEL_HEAVY_TAIL_GRID = PRIMARY_TAIL_LEVEL_ARCHITECTURE

No class is selected.

## Tail parameter

For T1:

    G7_TAIL_LEVEL_COUNT = 3

    G7_TAIL_LEVEL_L1_DF = Decimal("12")

    G7_TAIL_LEVEL_L2_DF = Decimal("8")

    G7_TAIL_LEVEL_L3_DF = Decimal("6")

    G7_TAIL_SEVERITY_ORDER =
        L1_INTERIOR_LT_L2_ADVERSE_LT_L3_BOUNDARY_PROXIMAL

    G7_DF_ORDER =
        G7_TAIL_LEVEL_L1_DF
        > G7_TAIL_LEVEL_L2_DF
        > G7_TAIL_LEVEL_L3_DF
        > Decimal("4")

    G7_L1_FOURTH_MOMENT =
        Decimal("3.75")

    G7_L2_FOURTH_MOMENT =
        Decimal("4.5")

    G7_L3_FOURTH_MOMENT =
        Decimal("6")

    G7_L1_EXCESS_KURTOSIS =
        Decimal("0.75")

    G7_L2_EXCESS_KURTOSIS =
        Decimal("1.5")

    G7_L3_EXCESS_KURTOSIS =
        Decimal("3")

    G7_L1_DF_BOUNDARY_MARGIN =
        Decimal("8")

    G7_L2_DF_BOUNDARY_MARGIN =
        Decimal("4")

    G7_L3_DF_BOUNDARY_MARGIN =
        Decimal("2")

    G7_TAIL_GRID_AUTHORITY =
        DETERMINISTIC_DESIGN_ENVELOPE

    G7_STUDENT_T_DF = MULTI_LEVEL_12_8_6

The primary value must satisfy:

    G7_STUDENT_T_DF > Decimal("4")

It must not be selected from empirical market fitting or synthetic outcomes.

## Scale normalization

Primary requirement:

    G7_MEAN_NORMALIZATION = ZERO

    G7_VARIANCE_NORMALIZATION = UNIT

## Fourth-moment authority

For standardized Student-t:

    G7_STANDARDIZED_T_FOURTH_MOMENT =
        Decimal("3")
        * (nu - Decimal("2"))
        / (nu - Decimal("4"))

This remains a candidate analytical identity until T1 is frozen.

## Current disposition

    G7_GENERATOR_FORM = T1_STANDARDIZED_STUDENT_T

    G7_FORM_T1_STANDARDIZED_STUDENT_T = PRIMARY_HEAVY_TAIL_LAW

    G7_FORM_T2_SYMMETRIC_GAUSSIAN_MIXTURE = SECONDARY_TAIL_SHAPE_SENSITIVITY

    G7_FORM_T3_GENERALIZED_ERROR = SECONDARY_CANDIDATE

    G7_FORM_T4_MARKET_FITTED = PROHIBITED

    G7_FORM_T5_RESULT_DEPENDENT = PROHIBITED

    G7_TAIL_LEVEL_ARCHITECTURE = H2_MULTI_LEVEL_HEAVY_TAIL_GRID

    H1_SINGLE_CANONICAL_HEAVY_TAIL = SECONDARY_MINIMAL_ARCHITECTURE

    H2_MULTI_LEVEL_HEAVY_TAIL_GRID = PRIMARY_TAIL_LEVEL_ARCHITECTURE

    G7_STUDENT_T_DF = MULTI_LEVEL_12_8_6

    G7_MEAN_NORMALIZATION = ZERO

    G7_VARIANCE_NORMALIZATION = UNIT

    G7_FOURTH_MOMENT = LEVEL_SPECIFIC_EXACT_ANALYTICAL

    D1_SYNTHETIC_PARAMETER_GRID = UNRESOLVED

    D1_SYNTHETIC_GRID_CARDINALITY = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    M1_CONFIDENCE_LEVEL = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No G7 distribution is selected.

No simulation is authorized.
