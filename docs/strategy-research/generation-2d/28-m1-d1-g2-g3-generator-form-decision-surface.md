# Generation-2D M1 D1 G2/G3 Generator-Form Decision Surface

## Status

DESIGN DECISION SURFACE - GENERATOR FORM UNRESOLVED

This document defines the admissible mathematical forms for the mandatory
positive and negative short-range dependence generators.

It does not select a generator form.

It does not select dependence coefficients.

It does not authorize synthetic execution.

## Scientific requirement

The selected G2/G3 forms must:

- satisfy the frozen strong-mixing short-range dependence envelope;
- admit finite fourth moments;
- have deterministic parameter semantics;
- support both positive and negative dependence cases where mathematically valid;
- avoid market-data fitting;
- be simple enough for independent reproduction.

## Candidate forms

### A1 - Gaussian AR(1)-type process

    G2_G3_FORM_A1_GAUSSIAN_AR1 = PRIMARY_FORM

Strengths:

- direct interpretable dependence coefficient;
- positive and negative dependence are both representable;
- stationary admissibility boundary is explicit;
- simple deterministic simulation.

Requirement:

The exact initialization and finite-horizon treatment must be frozen.

### A2 - Finite-order moving-average process

    G2_G3_FORM_A2_FINITE_MA = SECONDARY_VALIDATION_FORM

Strengths:

- exact finite dependence range;
- simple short-range construction.

Weakness:

- coefficient meaning differs from AR-type persistence;
- may exercise a narrower dependence shape.

### A3 - Generic linear short-range process

    G2_G3_FORM_A3_LINEAR_PROCESS = DEFERRED

Strength:

- broader coverage of the strong-mixing envelope.

Weakness:

- substantially larger parameter and validation surface.

### A4 - Empirically fitted dependence process

    G2_G3_FORM_A4_MARKET_FITTED = PROHIBITED

No Generation-2C or future P3 evidence may determine the primary generator
form.

### A5 - Result-dependent form selection

    G2_G3_FORM_A5_RESULT_DEPENDENT_SELECTION = PROHIBITED

## Selection principle

Prefer the simplest form that:

- exercises both positive and negative short-range dependence;
- has explicit admissibility boundaries;
- preserves finite-fourth-moment behavior;
- permits deterministic prospective parameter grids;
- adequately challenges finite-horizon D1 coverage.

Complexity alone is not scientific coverage.

## Current disposition

    G2_GENERATOR_FORM = A1_GAUSSIAN_AR1

    G3_GENERATOR_FORM = A1_GAUSSIAN_AR1

    G2_G3_FORM_A1_GAUSSIAN_AR1 = PRIMARY_FORM

    G2_G3_FORM_A2_FINITE_MA = SECONDARY_VALIDATION_FORM

    G2_G3_FORM_A3_LINEAR_PROCESS = DEFERRED

    G2_G3_FORM_A4_MARKET_FITTED = PROHIBITED

    G2_G3_FORM_A5_RESULT_DEPENDENT_SELECTION = PROHIBITED

    G2_AR1_COEFFICIENT_VALUES = UNRESOLVED

    G3_AR1_COEFFICIENT_VALUES = UNRESOLVED

    G2_G3_AR1_INITIALIZATION = UNRESOLVED

    G2_G3_AR1_INNOVATION_SCALE = UNRESOLVED

    G2_DEPENDENCE_STRENGTH_VALUES = UNRESOLVED

    G3_DEPENDENCE_STRENGTH_VALUES = UNRESOLVED

    G2_G3_NUMERICAL_DEPENDENCE_GRID =
        BLOCKED_BY_GENERATOR_FORM

    D1_SYNTHETIC_GRID_CARDINALITY = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED
