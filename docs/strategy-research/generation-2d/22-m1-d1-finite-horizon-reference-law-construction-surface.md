# Generation-2D M1 D1 Finite-Horizon Reference-Law Construction Surface

## Status

DESIGN DECISION SURFACE - FINITE-HORIZON LAW CONSTRUCTION UNRESOLVED

The selected D1 reference-law architecture is:

    RLB_FINITE_HORIZON_CALIBRATED

This document defines how the finite-horizon reference law may later be
constructed.

It does not execute calibration.

It does not select a critical value.

It does not select D1 as the final M1 construction.

## Candidate construction classes

### F1 - Deterministic synthetic null calibration

    D1_FINITE_HORIZON_LAW_F1_SYNTHETIC_NULL = SELECTED_ARCHITECTURE_CLASS

A prospectively frozen synthetic dependence family is used to characterize
finite-horizon one-sided coverage under the frozen M1 dependence envelope.

All generators, parameters, seeds, replication counts, and acceptance rules
must be frozen before execution.

### F2 - Universal numerical reference law

    D1_FINITE_HORIZON_LAW_F2_UNIVERSAL_NUMERICAL = NOT_CURRENTLY_ESTABLISHED

A universal finite-horizon law may be used only if the exact D1 statistic and
bandwidth rule admit a scientifically justified candidate-independent law.

No such Generation-2D law is currently established.

### F3 - Conservative envelope critical value

    D1_FINITE_HORIZON_LAW_F3_WORST_CASE_ENVELOPE = CANDIDATE_IF_VALIDATED

A critical value may be chosen to satisfy coverage across every preregistered
member of the frozen dependence envelope.

The envelope and validation rule must be frozen prospectively.

### F4 - Calibration-data-derived reference law

    D1_FINITE_HORIZON_LAW_F4_MARKET_DATA_DERIVED = PROHIBITED_FOR_PRIMARY

The reference law must not be fitted from the same market calibration evidence
used to select the P3 threshold.

### F5 - Result-dependent construction selection

    D1_FINITE_HORIZON_LAW_F5_RESULT_DEPENDENT_SELECTION = PROHIBITED

The construction must not be switched after observing coverage, threshold,
retention, or performance outcomes.

## Separation of scientific layers

Reference-law validation evidence is method-validation evidence.

It is distinct from:

    future P3 threshold calibration evidence

and from:

    later independent Generation-2D evaluation evidence

Synthetic method validation does not consume or authorize either market-data
population.

## Required future freeze

Before finite-horizon reference-law validation executes, a later contract must
freeze:

- exact D1 statistic;
- exact B2 horizon-only bandwidth function;
- calibration horizon T;
- frozen dependence-generator family;
- moment and mixing parameter grid;
- degeneracy cases;
- simulation replication count;
- deterministic seed derivation;
- confidence/coverage acceptance rule;
- numerical precision rules;
- failure and remediation semantics.

## Current disposition

    D1_FINITE_HORIZON_REFERENCE_LAW_CONSTRUCTION = F1_SYNTHETIC_NULL

    D1_FINITE_HORIZON_LAW_F1_SYNTHETIC_NULL = SELECTED_ARCHITECTURE_CLASS

    D1_FINITE_HORIZON_LAW_F2_UNIVERSAL_NUMERICAL =
        CANDIDATE_IF_ESTABLISHED

    D1_FINITE_HORIZON_LAW_F3_WORST_CASE_ENVELOPE =
        CANDIDATE_IF_VALIDATED

    D1_FINITE_HORIZON_LAW_F4_MARKET_DATA_DERIVED =
        PROHIBITED_FOR_PRIMARY

    D1_FINITE_HORIZON_LAW_F5_RESULT_DEPENDENT_SELECTION =
        PROHIBITED

    D1_CRITICAL_VALUE = UNRESOLVED

    D1_BANDWIDTH_VALUE = UNRESOLVED

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

    M1_CONFIDENCE_LEVEL = UNRESOLVED

    P3_NUMERICAL_RISK_BUDGET_LIMIT = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED
