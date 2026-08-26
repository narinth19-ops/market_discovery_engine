# Generation-2D M1 D1 Synthetic Parameter-Grid Decision Surface

## Status

DESIGN DECISION SURFACE - PARAMETER VALUES UNRESOLVED

The mandatory synthetic generator family is frozen as:

    G1_G2_G3_G4_G5_G6_G7_G8_MANDATORY

This document freezes the parameter dimensions that the later validation grid
must represent.

It does not select numerical parameter values.

It does not define grid cardinality.

It does not authorize simulation.

## G1 independent baseline

Required dimensions:

    G1_LOCATION_PARAMETER = REQUIRED
    G1_SCALE_PARAMETER = REQUIRED

Purpose:

Establish the independent finite-variance baseline and numerical sanity case.

## G2 positive short-range dependence

Required dimensions:

    G2_DEPENDENCE_STRENGTH = REQUIRED
    G2_INNOVATION_SCALE = REQUIRED

The positive-dependence dimension must contain more than one prospectively
frozen strength level.

No observed Generation-2D autocorrelation may select those values.

## G3 negative short-range dependence

Required dimensions:

    G3_DEPENDENCE_STRENGTH = REQUIRED
    G3_INNOVATION_SCALE = REQUIRED

The grid must exercise scientifically admissible negative short-range
dependence without using market outcomes to select its strength.

## G4 heteroskedasticity

Required dimensions:

    G4_VARIANCE_CONTRAST = REQUIRED
    G4_VARIANCE_PATTERN = REQUIRED

The eventual pattern must be deterministic or prospectively stochastic under a
separately frozen rule.

## G5 volatility clustering

Required dimensions:

    G5_PERSISTENCE = REQUIRED
    G5_INNOVATION_SCALE = REQUIRED
    G5_VARIANCE_RESPONSE = REQUIRED

The later generator must satisfy the finite-fourth-moment boundary required by
the frozen M1 dependence envelope.

## G6 skewed finite-fourth-moment behavior

Required dimensions:

    G6_SKEWNESS_CLASS = REQUIRED
    G6_SCALE_PARAMETER = REQUIRED

At least one non-symmetric finite-fourth-moment construction must be present.

## G7 heavy-tailed finite-fourth-moment behavior

Required dimensions:

    G7_TAIL_HEAVINESS = REQUIRED
    G7_SCALE_PARAMETER = REQUIRED

All selected tail cases must retain a finite fourth moment.

Cases violating the frozen finite-fourth-moment envelope are not primary
in-envelope validation cells.

## G8 near-degenerate long-run variance

Required dimensions:

    G8_LONG_RUN_VARIANCE_PROXIMITY = REQUIRED
    G8_DEGENERACY_CLASS = REQUIRED

This family exists to validate fail-closed behavior.

It must include:

    EXACT_DEGENERATE_CASE = REQUIRED

    NEAR_DEGENERATE_CASE = REQUIRED

No favorable confidence conclusion may be issued when the variance
construction is scientifically invalid.

## Cross-family rules

The eventual parameter grid must:

- include every mandatory generator family;
- be frozen before synthetic execution;
- be deterministic and identity-bound;
- not remove failed cells;
- not add cells after inspecting validation output;
- distinguish in-envelope coverage cells from fail-closed diagnostic cells.

## Current disposition

    D1_SYNTHETIC_PARAMETER_DIMENSIONS =
        G1_G2_G3_G4_G5_G6_G7_G8_FROZEN

    D1_SYNTHETIC_PARAMETER_VALUES = UNRESOLVED

    D1_SYNTHETIC_PARAMETER_GRID = UNRESOLVED

    D1_SYNTHETIC_GRID_CARDINALITY = UNRESOLVED

    D1_SYNTHETIC_HORIZON_SET = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_SEED_DERIVATION = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

    M1_CONFIDENCE_LEVEL = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No numerical parameter value is selected.

No synthetic execution is authorized.
