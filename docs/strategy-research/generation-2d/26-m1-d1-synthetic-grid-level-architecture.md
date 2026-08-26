# Generation-2D M1 D1 Synthetic Grid-Level Architecture

## Status

DESIGN CONTRACT - GRID LEVEL CLASSES FROZEN, VALUES UNRESOLVED

The parameter-value authority architecture is frozen as:

    V2_V3_PRIMARY_WITH_V1_SUPPLEMENTARY

This contract freezes the qualitative grid levels that later numerical
parameter values must instantiate.

It does not select any numerical parameter value.

It does not define grid cardinality.

It does not authorize synthetic execution.

## Grid-level classes

### L0 - Baseline

    D1_GRID_LEVEL_BASELINE = MANDATORY

Purpose:

- numerical sanity;
- simplest valid member of a generator family;
- reference behavior against which more adverse cells are compared.

### L1 - Interior

    D1_GRID_LEVEL_INTERIOR = MANDATORY

Purpose:

- represent ordinary admissible in-envelope behavior;
- avoid validating only at trivial or boundary conditions.

### L2 - Adverse in-envelope

    D1_GRID_LEVEL_ADVERSE_IN_ENVELOPE = MANDATORY

Purpose:

- exercise materially difficult but still scientifically admissible conditions;
- test finite-horizon coverage where dependence, skewness, tails, or variance
  structure are more demanding.

This level must remain within the frozen M1 scientific envelope.

### L3 - Boundary

    D1_GRID_LEVEL_BOUNDARY = MANDATORY_WHERE_DEFINED

Purpose:

- exercise prospectively defined theoretical or scientific boundaries;
- support V3 theoretical-boundary authority.

A boundary case must not be invented from observed validation failures.

### L4 - Fail closed

    D1_GRID_LEVEL_FAIL_CLOSED = MANDATORY_WHERE_APPLICABLE

Purpose:

- verify deterministic rejection or invalidation when the confidence
  construction is scientifically undefined or invalid.

This level is mandatory for G8 and any other generator where invalidity can be
defined prospectively.

## Generator-to-level requirement

The later parameter-grid contract must explicitly map every G1-G8 generator to
its required level set.

At minimum:

    G1 -> L0, L1

    G2 -> L1, L2, L3 where a valid boundary is defined

    G3 -> L1, L2, L3 where a valid boundary is defined

    G4 -> L0 or L1, L2

    G5 -> L1, L2, L3 where a valid boundary is defined

    G6 -> L1, L2

    G7 -> L1, L2, L3 where finite-fourth-moment boundary semantics permit

    G8 -> L3, L4

These mappings define qualitative coverage only.

They do not select numerical parameter values.

## Cross-grid rules

Every mandatory grid cell must be:

- prospectively frozen;
- identity-bound;
- evaluated if execution is later authorized;
- retained even if it fails;
- classified as either coverage-bearing or fail-closed diagnostic.

No result-dependent:

- level deletion;
- level insertion;
- level reclassification;
- boundary movement;
- parameter refinement

is permitted.

## Current disposition

    D1_SYNTHETIC_GRID_LEVEL_ARCHITECTURE =
        L0_BASELINE_L1_INTERIOR_L2_ADVERSE_L3_BOUNDARY_L4_FAIL_CLOSED

    D1_GRID_LEVEL_BASELINE = MANDATORY

    D1_GRID_LEVEL_INTERIOR = MANDATORY

    D1_GRID_LEVEL_ADVERSE_IN_ENVELOPE = MANDATORY

    D1_GRID_LEVEL_BOUNDARY = MANDATORY_WHERE_DEFINED

    D1_GRID_LEVEL_FAIL_CLOSED = MANDATORY_WHERE_APPLICABLE

    D1_SYNTHETIC_PARAMETER_VALUES = UNRESOLVED

    D1_SYNTHETIC_PARAMETER_GRID = UNRESOLVED

    D1_SYNTHETIC_GRID_CARDINALITY = UNRESOLVED

    D1_SYNTHETIC_HORIZON_SET = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No numerical grid value is selected.

No simulation is authorized.
