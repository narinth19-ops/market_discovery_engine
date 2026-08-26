# Generation-2D M1 D1 G5 Persistence-Definition Decision Surface

## Status

DESIGN DECISION SURFACE - G5 PERSISTENCE DEFINITION UNRESOLVED

The primary G5 generator form is frozen as:

    V1_GARCH11

This document defines the admissible persistence semantics for the primary
GARCH(1,1)-type synthetic generator.

It does not select alpha.

It does not select beta.

It does not select numerical persistence levels.

It does not authorize synthetic execution.

## Primary GARCH(1,1) structure

The primary form is:

    X_t =
        sigma_t * epsilon_t

    sigma_t^2 =
        omega
        + alpha * X_(t-1)^2
        + beta * sigma_(t-1)^2

with prospectively frozen innovation, initialization, normalization, and
finite-moment authority.

## Candidate persistence definitions

### P1 - Alpha plus beta

    G5_PERSISTENCE_P1_ALPHA_PLUS_BETA = PRIMARY_PERSISTENCE_DEFINITION

Define:

    persistence =
        alpha + beta

Strengths:

- standard first-order conditional-variance persistence quantity;
- directly controls decay of variance shocks in GARCH(1,1);
- dimensionless;
- separates total persistence from the later alpha/beta allocation decision;
- simple to grid prospectively.

Scientific limitation:

    alpha + beta < 1

is sufficient for finite unconditional variance under the standard construction,
but does not by itself guarantee a finite fourth moment.

Therefore P1 must be paired with a separate finite-fourth-moment admissibility
guard.

### P2 - Beta only

    G5_PERSISTENCE_P2_BETA_ONLY = INSUFFICIENT_AS_SOLE_PERSISTENCE_DEFINITION

Strength:

- beta directly represents conditional-variance carryover.

Weakness:

- ignores the ARCH feedback contribution alpha;
- two processes with equal beta but different alpha need not have equal total
  volatility persistence.

### P3 - Half-life derived from alpha plus beta

    G5_PERSISTENCE_P3_HALF_LIFE = SECONDARY_DERIVED_DIAGNOSTIC

A persistence half-life may be derived deterministically from alpha + beta.

Strength:

- intuitive temporal interpretation.

Weakness:

- derivative quantity rather than primitive parameter authority;
- becomes unstable near the unit boundary;
- unnecessary as the primary grid variable.

### P4 - Empirically fitted persistence

    G5_PERSISTENCE_P4_MARKET_FITTED = PROHIBITED

### P5 - Result-dependent persistence definition

    G5_PERSISTENCE_P5_RESULT_DEPENDENT = PROHIBITED

## Finite-fourth-moment boundary

The frozen Generation-2D dependence envelope requires finite fourth moments.

Therefore the eventual G5 alpha/beta grid must satisfy a separately frozen
fourth-moment admissibility condition for the selected innovation law.

For standardized Gaussian innovations, the standard GARCH(1,1) fourth-moment
condition is:

    3 * alpha^2
    + 2 * alpha * beta
    + beta^2
    < 1

This formula is design authority only if Gaussian innovations are later frozen.

Therefore:

    G5_FOURTH_MOMENT_CONDITION =
        THREE_ALPHA_SQUARED_PLUS_TWO_ALPHA_BETA_PLUS_BETA_SQUARED_LT_ONE

No numerical alpha/beta cell may be frozen as primary G5 validation evidence
until the applicable fourth-moment condition is authoritative.

## Scientific ordering

Current scientific ordering:

    P1 = STRONGEST_PRIMARY_CANDIDATE

    P2 = INSUFFICIENT_AS_SOLE_PERSISTENCE_DEFINITION

    P3 = SECONDARY_DERIVED_DIAGNOSTIC

    P4 = PROHIBITED

    P5 = PROHIBITED

Reason:

P1 cleanly separates:

    total persistence

from:

    alpha/beta allocation

which is the next independent scientific decision.

No persistence definition is selected by this document.

## Current disposition

    G5_PERSISTENCE_DEFINITION = ALPHA_PLUS_BETA

    G5_PERSISTENCE_P1_ALPHA_PLUS_BETA = PRIMARY_PERSISTENCE_DEFINITION

    G5_PERSISTENCE_P2_BETA_ONLY = INSUFFICIENT_AS_SOLE_PERSISTENCE_DEFINITION

    G5_PERSISTENCE_P3_HALF_LIFE = SECONDARY_DERIVED_DIAGNOSTIC

    G5_PERSISTENCE_P4_MARKET_FITTED = PROHIBITED

    G5_PERSISTENCE_P5_RESULT_DEPENDENT = PROHIBITED

    G5_FOURTH_MOMENT_CONDITION =
        THREE_ALPHA_SQUARED_PLUS_TWO_ALPHA_BETA_PLUS_BETA_SQUARED_LT_ONE

    G5_PERSISTENCE_IDENTITY =
        persistence = alpha + beta

    G5_PERSISTENCE_DOMAIN =
        Decimal("0") <= persistence < Decimal("1")

    G5_PRIMARY_GAUSSIAN_FOURTH_MOMENT_GUARD =
        Decimal("3") * alpha^2
        + Decimal("2") * alpha * beta
        + beta^2
        < Decimal("1")

    G5_ALPHA_BETA_ALLOCATION_RULE = UNRESOLVED

    G5_L1_PERSISTENCE = UNRESOLVED

    G5_L2_PERSISTENCE = UNRESOLVED

    G5_L3_BOUNDARY_PROXIMAL_PERSISTENCE = UNRESOLVED

    G5_INNOVATION_DISTRIBUTION = UNRESOLVED

    G5_VARIANCE_INITIALIZATION = UNRESOLVED

    G5_UNCONDITIONAL_VARIANCE_NORMALIZATION = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No persistence value is selected.

No simulation is authorized.
