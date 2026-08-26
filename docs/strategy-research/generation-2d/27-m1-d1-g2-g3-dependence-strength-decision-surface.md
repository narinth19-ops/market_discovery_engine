# Generation-2D M1 D1 G2/G3 Dependence-Strength Decision Surface

## Status

DESIGN DECISION SURFACE - NUMERICAL DEPENDENCE VALUES UNRESOLVED

The primary synthetic parameter-value authority is:

    V2_V3_PRIMARY_WITH_V1_SUPPLEMENTARY

The grid-level architecture is:

    L0_BASELINE_L1_INTERIOR_L2_ADVERSE_L3_BOUNDARY_L4_FAIL_CLOSED

This document defines the scientific decision surface for the G2 positive and
G3 negative short-range dependence strengths.

It does not select numerical dependence coefficients.

It does not authorize synthetic execution.

## Scientific role

G2 and G3 must test finite-horizon D1 coverage under non-independent monthly
behavior allowed by the frozen strong-mixing envelope.

The synthetic values are validation-design quantities.

They are not estimates of historical XAUUSD autocorrelation.

## G2 positive dependence

Required qualitative levels:

    G2_L1_POSITIVE_INTERIOR = REQUIRED

    G2_L2_POSITIVE_ADVERSE_IN_ENVELOPE = REQUIRED

    G2_L3_POSITIVE_BOUNDARY = REQUIRED_IF_SCIENTIFICALLY_DEFINED

The numerical values remain:

    G2_DEPENDENCE_STRENGTH_VALUES = UNRESOLVED

The values must be prospectively chosen to distinguish materially different
positive dependence regimes without fitting Generation-2C observations.

## G3 negative dependence

Required qualitative levels:

    G3_L1_NEGATIVE_INTERIOR = REQUIRED

    G3_L2_NEGATIVE_ADVERSE_IN_ENVELOPE = REQUIRED

    G3_L3_NEGATIVE_BOUNDARY = REQUIRED_IF_SCIENTIFICALLY_DEFINED

The numerical values remain:

    G3_DEPENDENCE_STRENGTH_VALUES = UNRESOLVED

Negative-dependence values must remain compatible with the exact generator
construction eventually frozen for G3.

## Boundary semantics

A numerical L3 value may be frozen only when a genuine theoretical or
scientific admissibility boundary exists for the selected generator.

A convenient extreme number is not automatically a scientific boundary.

Therefore:

    G2_POSITIVE_BOUNDARY_VALUE = UNRESOLVED

    G3_NEGATIVE_BOUNDARY_VALUE = UNRESOLVED

## Authority rules

Permitted:

    G2_G3_V2_INTERIOR_AUTHORITY =
        DETERMINISTIC_DESIGN_ENVELOPE

    G2_G3_V3_BOUNDARY_AUTHORITY =
        THEORETICAL_BOUNDARY_CASES

    G2_G3_V1_SUPPLEMENTARY_AUTHORITY =
        EXTERNAL_SCIENTIFIC_AUTHORITY

Prohibited:

    GENERATION_2C_AUTOCORRELATION_FITTING = PROHIBITED

    P3_CALIBRATION_AUTOCORRELATION_FITTING = PROHIBITED

    RESULT_DEPENDENT_DEPENDENCE_GRID_REFINEMENT = PROHIBITED

## Generator-form dependency

Exact dependence coefficients must not be selected before the mathematical
generator form is frozen.

For example, an AR-type coefficient, MA-type coefficient, or another
short-range construction does not have identical admissibility semantics.

Therefore:

    G2_GENERATOR_FORM = UNRESOLVED

    G3_GENERATOR_FORM = UNRESOLVED

    G2_G3_NUMERICAL_DEPENDENCE_GRID = BLOCKED_BY_GENERATOR_FORM

## Current disposition

    G2_G3_DEPENDENCE_STRENGTH_DECISION_SURFACE = OPEN

    G2_DEPENDENCE_STRENGTH_VALUES = UNRESOLVED

    G3_DEPENDENCE_STRENGTH_VALUES = UNRESOLVED

    G2_POSITIVE_BOUNDARY_VALUE = UNRESOLVED

    G3_NEGATIVE_BOUNDARY_VALUE = UNRESOLVED

    G2_GENERATOR_FORM = UNRESOLVED

    G3_GENERATOR_FORM = UNRESOLVED

    G2_G3_NUMERICAL_DEPENDENCE_GRID =
        BLOCKED_BY_GENERATOR_FORM

    D1_SYNTHETIC_PARAMETER_VALUES = UNRESOLVED

    D1_SYNTHETIC_GRID_CARDINALITY = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No numerical dependence value is selected.

No simulation is authorized.
