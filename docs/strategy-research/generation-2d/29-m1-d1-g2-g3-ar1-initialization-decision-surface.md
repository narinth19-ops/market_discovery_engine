# Generation-2D M1 D1 G2/G3 AR(1) Initialization Decision Surface

## Status

DESIGN DECISION SURFACE - AR(1) INITIALIZATION UNRESOLVED

The primary G2/G3 generator form is:

    A1_GAUSSIAN_AR1

This document defines admissible finite-horizon initialization architectures.

It does not select rho.

It does not select innovation scale.

It does not authorize synthetic execution.

## Scientific issue

For short finite horizons, initialization can materially alter the distribution
of an AR(1) path.

Initialization therefore belongs to the scientific contract and must not be
left to implementation convenience.

## Candidate architectures

### I1 - Exact stationary initialization

    AR1_INIT_I1_EXACT_STATIONARY = PRIMARY_INITIALIZATION

The initial state is drawn from the exact stationary distribution implied by
the prospectively frozen rho and innovation variance.

Strengths:

- removes arbitrary transient startup effects;
- directly represents the stationary AR(1) process;
- no burn-in length is required;
- especially appropriate for finite-horizon coverage validation.

Requirement:

    abs(rho) < 1

and the exact stationary variance construction must be deterministic.

### I2 - Deterministic zero initialization

    AR1_INIT_I2_ZERO_STATE = SECONDARY_TRANSIENT_DIAGNOSTIC

The process begins at exactly zero.

Strength:

- maximally simple and deterministic.

Weakness:

- introduces a finite-horizon transient;
- the transient varies materially with rho;
- does not represent the stationary process over a short horizon.

### I3 - Prospectively frozen burn-in

    AR1_INIT_I3_FIXED_BURN_IN = DEFERRED

The process begins from a deterministic state and discards a prospectively
frozen burn-in interval before retaining the evaluation horizon.

Strength:

- can approximate stationary behavior.

Weakness:

- introduces a new burn-in-length decision;
- finite burn-in adequacy depends on rho;
- unnecessary if exact stationary initialization is available.

### I4 - Data-fitted initial state

    AR1_INIT_I4_MARKET_FITTED = PROHIBITED

No historical or future P3 market observation may determine the synthetic
initial state.

### I5 - Result-dependent initialization

    AR1_INIT_I5_RESULT_DEPENDENT = PROHIBITED

Initialization must not be changed after inspecting synthetic coverage.

## Selection principle

Prefer the architecture that represents the intended stochastic process while
adding the fewest finite-horizon transients and tuning decisions.

Current scientific ordering:

    I1 = STRONGEST_PRIMARY_CANDIDATE

    I2 = SECONDARY_TRANSIENT_DIAGNOSTIC

    I3 = DEFERRED_UNLESS_STATIONARY_INITIALIZATION_UNAVAILABLE

    I4 = PROHIBITED

    I5 = PROHIBITED

No initialization architecture is selected by this document.

## Current disposition

    G2_G3_AR1_INITIALIZATION = I1_EXACT_STATIONARY

    AR1_INIT_I1_EXACT_STATIONARY = PRIMARY_INITIALIZATION

    AR1_INIT_I2_ZERO_STATE = SECONDARY_TRANSIENT_DIAGNOSTIC

    AR1_INIT_I3_FIXED_BURN_IN = DEFERRED

    AR1_INIT_I4_MARKET_FITTED = PROHIBITED

    AR1_INIT_I5_RESULT_DEPENDENT = PROHIBITED

    G2_AR1_COEFFICIENT_VALUES = UNRESOLVED

    G3_AR1_COEFFICIENT_VALUES = UNRESOLVED

    G2_G3_AR1_INNOVATION_SCALE = UNRESOLVED

    D1_SYNTHETIC_GRID_CARDINALITY = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED
