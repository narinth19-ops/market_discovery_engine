# Generation-2D M1 D1 Synthetic Parameter-Value Authority Surface

## Status

DESIGN DECISION SURFACE - PARAMETER VALUE AUTHORITY UNRESOLVED

The G1-G8 parameter dimensions are already frozen.

This document defines admissible authority classes for selecting their later
numerical values.

It does not select any parameter value.

It does not authorize synthetic execution.

## Authority classes

### V1 - Externally established scientific values

    V1_EXTERNAL_SCIENTIFIC_AUTHORITY = SUPPLEMENTARY_AUTHORITY

Values may be used when supported by independently established theory,
methodological literature, or externally justified scientific conventions.

The authority must be documented before validation execution.

### V2 - Deterministic design-envelope values

    V2_DETERMINISTIC_DESIGN_ENVELOPE = PRIMARY_INTERIOR_GRID_AUTHORITY

Values may be defined prospectively to span scientifically meaningful weak,
moderate, and adverse-but-in-envelope cases.

The rule must be deterministic and frozen before execution.

Values must not be chosen from observed Generation-2C behavior.

### V3 - Boundary-oriented values

    V3_THEORETICAL_BOUNDARY_CASES = PRIMARY_BOUNDARY_GRID_AUTHORITY

Values may deliberately exercise:

- weak dependence;
- stronger admissible dependence;
- near-degenerate variance;
- finite-fourth-moment tail boundaries.

Such values must arise from the scientific envelope, not market outcomes.

### V4 - Generation-2C empirical fitting

    V4_GENERATION_2C_EMPIRICAL_FITTING = PROHIBITED_FOR_PRIMARY

Generation-2C is design evidence only.

Its observed autocorrelation, volatility clustering, skewness, tails, or other
empirical quantities must not select the primary synthetic validation grid.

### V5 - Future P3 calibration-data fitting

    V5_P3_CALIBRATION_DATA_FITTING = PROHIBITED_FOR_METHOD_VALIDATION

Future P3 calibration evidence is reserved for threshold calibration and must
not determine the validation method intended to certify that calibration.

### V6 - Result-dependent refinement

    V6_RESULT_DEPENDENT_PARAMETER_REFINEMENT = PROHIBITED

The grid must not be changed after inspecting synthetic validation failures,
coverage results, critical values, or later portfolio outcomes.

## Required design principle

The synthetic grid must represent the frozen scientific envelope rather than
estimate the historical market-generating process.

Its purpose is method validity under declared conditions, not empirical model
fitting.

## Current disposition

    D1_SYNTHETIC_PARAMETER_VALUE_AUTHORITY = V2_V3_PRIMARY_WITH_V1_SUPPLEMENTARY

    V1_EXTERNAL_SCIENTIFIC_AUTHORITY = SUPPLEMENTARY_AUTHORITY

    V2_DETERMINISTIC_DESIGN_ENVELOPE = PRIMARY_INTERIOR_GRID_AUTHORITY

    V3_THEORETICAL_BOUNDARY_CASES = PRIMARY_BOUNDARY_GRID_AUTHORITY

    V4_GENERATION_2C_EMPIRICAL_FITTING =
        PROHIBITED_FOR_PRIMARY

    V5_P3_CALIBRATION_DATA_FITTING =
        PROHIBITED_FOR_METHOD_VALIDATION

    V6_RESULT_DEPENDENT_PARAMETER_REFINEMENT =
        PROHIBITED

    D1_SYNTHETIC_PARAMETER_VALUES = UNRESOLVED

    D1_SYNTHETIC_PARAMETER_GRID = UNRESOLVED

    D1_SYNTHETIC_GRID_CARDINALITY = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No numerical parameter value is selected.

No market evidence is consumed.

No simulation is authorized.
