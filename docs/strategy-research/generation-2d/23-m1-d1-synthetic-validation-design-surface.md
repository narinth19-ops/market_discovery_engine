# Generation-2D M1 D1 Synthetic Validation Design Surface

## Status

DESIGN DECISION SURFACE - SYNTHETIC VALIDATION PARAMETERS UNRESOLVED

The selected finite-horizon reference-law construction architecture is:

    F1_SYNTHETIC_NULL

This document defines the remaining synthetic method-validation decisions.

It does not execute simulation.

It does not select a critical value.

It does not authorize D1 as the final M1 construction.

## Validation objective

Synthetic validation must determine whether the eventual D1 one-sided upper
confidence construction achieves prospectively acceptable finite-horizon
coverage under the frozen Generation-2D dependence envelope.

Synthetic evidence is method-validation evidence only.

It is not P3 market calibration evidence.

It is not Generation-2D evaluation evidence.

## Generator-family decision surface

The synthetic null family must cover scientifically material behavior allowed
by the frozen envelope.

Candidate generator dimensions include:

    G1_INDEPENDENT_BASELINE = MANDATORY

    G2_POSITIVE_SHORT_RANGE_DEPENDENCE = MANDATORY

    G3_NEGATIVE_SHORT_RANGE_DEPENDENCE = MANDATORY

    G4_HETEROSKEDASTIC = MANDATORY

    G5_VOLATILITY_CLUSTERED = MANDATORY

    G6_SKEWED_FINITE_FOURTH_MOMENT = MANDATORY

    G7_HEAVY_TAILED_FINITE_FOURTH_MOMENT = MANDATORY

    G8_NEAR_DEGENERATE_LONG_RUN_VARIANCE = MANDATORY_FAIL_CLOSED

Exact generator equations and parameter values remain unresolved.

## Parameter-grid boundary

The generator parameter grid must be frozen before simulation.

It must not be selected after observing:

- empirical coverage;
- critical values;
- resulting P3 thresholds;
- market calibration outcomes.

Current status:

    D1_SYNTHETIC_PARAMETER_GRID = UNRESOLVED

## Horizon coupling

Synthetic validation must evaluate the exact eventually frozen calibration
horizon and D1 B2 bandwidth rule.

Therefore:

    D1_SYNTHETIC_HORIZON_SET = UNRESOLVED

    D1_B2_EXACT_HORIZON_FUNCTION = UNRESOLVED

    D1_BANDWIDTH_VALUE = UNRESOLVED

No horizon-dependent validation run is authorized yet.

## Replication-count boundary

The replication count must be prospectively sufficient to adjudicate the
eventual coverage acceptance rule.

Current status:

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

Replication count must not be extended merely because observed validation
results are inconvenient or borderline.

## Deterministic seed derivation

Simulation must be reproducible.

The seed policy must be deterministic and identity-bound before execution.

Current status:

    D1_SYNTHETIC_SEED_DERIVATION = UNRESOLVED

No ad hoc or result-dependent reseeding is permitted.

## Coverage acceptance rule

The validation contract must prospectively define:

- nominal one-sided confidence level;
- true-parameter boundary used for coverage evaluation;
- allowed undercoverage tolerance;
- simultaneous treatment across mandatory generator cells;
- exact failure behavior;
- whether every mandatory cell must pass.

Current status:

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_TOLERANCE = UNRESOLVED

    D1_SYNTHETIC_MULTIPLE_CELL_RULE = UNRESOLVED

## Fail-closed cases

The eventual validation design must include fail-closed behavior for:

- non-finite statistics;
- non-positive variance estimates;
- degenerate or near-degenerate long-run variance;
- invalid generator parameters;
- invalid horizon/bandwidth combinations;
- incomplete mandatory validation cells.

No failed mandatory cell may be silently removed.

## Anti-adaptation boundary

The following are prohibited:

    RESULT_DEPENDENT_GENERATOR_SELECTION = PROHIBITED

    RESULT_DEPENDENT_PARAMETER_GRID = PROHIBITED

    RESULT_DEPENDENT_REPLICATION_EXTENSION = PROHIBITED

    RESULT_DEPENDENT_SEED_SELECTION = PROHIBITED

    RESULT_DEPENDENT_COVERAGE_RULE = PROHIBITED

## Current disposition

    D1_SYNTHETIC_VALIDATION_DESIGN = OPEN

    D1_SYNTHETIC_GENERATOR_FAMILY = G1_G2_G3_G4_G5_G6_G7_G8_MANDATORY

    D1_SYNTHETIC_PARAMETER_GRID = UNRESOLVED

    D1_SYNTHETIC_HORIZON_SET = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_SEED_DERIVATION = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

    M1_CONFIDENCE_LEVEL = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No simulation is authorized.

No critical value is selected.

No D1 construction authority is created.
