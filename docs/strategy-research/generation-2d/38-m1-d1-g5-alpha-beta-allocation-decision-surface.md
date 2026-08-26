# Generation-2D M1 D1 G5 Alpha/Beta Allocation Decision Surface

## Status

DESIGN DECISION SURFACE - G5 ALPHA/BETA ALLOCATION UNRESOLVED

The primary G5 generator form is:

    V1_GARCH11

The primary persistence definition is frozen as:

    persistence =
        alpha + beta

The primary innovation law is:

    I1_STANDARD_GAUSSIAN

with authoritative finite-fourth-moment guard:

    3 * alpha^2
    + 2 * alpha * beta
    + beta^2
    < 1

This document defines how a frozen total persistence value should later be
allocated between alpha and beta.

It does not select alpha.

It does not select beta.

It does not select numerical persistence levels.

It does not authorize synthetic execution.

## Scientific issue

Total persistence alone does not uniquely identify a GARCH(1,1) process.

For a fixed:

    p = alpha + beta

different alpha/beta pairs can produce materially different short-run
conditional-variance behavior.

Therefore the allocation rule must be frozen prospectively.

## Candidate allocation architectures

### A1 - Fixed alpha share of total persistence

    G5_ALLOCATION_A1_FIXED_ALPHA_SHARE = PRIMARY_ALLOCATION_RULE

Define a prospectively frozen share:

    q =
        alpha / (alpha + beta)

with:

    Decimal("0") < q < Decimal("1")

Then:

    alpha =
        q * persistence

    beta =
        (Decimal("1") - q) * persistence

Strengths:

- separates total persistence from shock-response allocation;
- one fixed q applies consistently across L1/L2/L3 persistence levels;
- deterministic;
- low-dimensional;
- allows the fourth-moment guard to be checked cell by cell.

### A2 - Fixed alpha value

    G5_ALLOCATION_A2_FIXED_ALPHA = INFERIOR_FOR_PRIMARY_CROSS_PERSISTENCE_COMPARISON

Define one prospectively fixed alpha and derive:

    beta =
        persistence - alpha

Weaknesses:

- the effective alpha share changes with persistence;
- comparison across L1/L2/L3 mixes persistence changes with allocation changes;
- can become infeasible at lower persistence levels.

### A3 - Multiple alpha-share sensitivity levels

    G5_ALLOCATION_A3_MULTI_ALPHA_SHARE = SECONDARY_SENSITIVITY_CANDIDATE

Multiple prospectively frozen alpha shares may be used as secondary sensitivity
cells.

Weakness:

- expands grid cardinality;
- creates an additional validation dimension;
- should not be primary unless independently justified.

### A4 - Market-fitted alpha/beta allocation

    G5_ALLOCATION_A4_MARKET_FITTED = PROHIBITED

### A5 - Result-dependent allocation

    G5_ALLOCATION_A5_RESULT_DEPENDENT = PROHIBITED

## Scientific ordering

Current scientific ordering:

    A1 = STRONGEST_PRIMARY_CANDIDATE

    A2 = INFERIOR_FOR_CROSS_PERSISTENCE_COMPARABILITY

    A3 = SECONDARY_SENSITIVITY_CANDIDATE

    A4 = PROHIBITED

    A5 = PROHIBITED

Reason:

A1 keeps the variance-response composition constant while total persistence
changes.

That isolates the persistence dimension more cleanly.

No allocation architecture is selected by this document.

## Allocation-share authority

If A1 is later selected, the exact alpha share q must itself be frozen before
numerical persistence values are executed.

Therefore:

    G5_ALPHA_SHARE = Decimal("0.10")

The share must not be estimated from:

- Generation-2C;
- future P3 calibration evidence;
- synthetic validation outcomes.

## Fourth-moment coupling

For:

    alpha = q * p

    beta = (1 - q) * p

the Gaussian fourth-moment guard becomes:

    p^2 * (
        3*q^2
        + 2*q*(1-q)
        + (1-q)^2
    ) < 1

This condition must hold for every primary persistence level.

The later L3 boundary-proximal persistence value must therefore remain inside
both:

    p < 1

and:

    finite-fourth-moment admissibility

for the frozen q.

## Current disposition

    G5_ALPHA_BETA_ALLOCATION_RULE = A1_FIXED_ALPHA_SHARE

    G5_ALLOCATION_A1_FIXED_ALPHA_SHARE = PRIMARY_ALLOCATION_RULE

    G5_ALLOCATION_A2_FIXED_ALPHA = INFERIOR_FOR_PRIMARY_CROSS_PERSISTENCE_COMPARISON

    G5_ALLOCATION_A3_MULTI_ALPHA_SHARE = SECONDARY_SENSITIVITY_CANDIDATE

    G5_ALLOCATION_A4_MARKET_FITTED = PROHIBITED

    G5_ALLOCATION_A5_RESULT_DEPENDENT = PROHIBITED

    G5_ALPHA_SHARE = Decimal("0.10")

    G5_BETA_SHARE =
        Decimal("0.90")

    G5_ALPHA_DERIVATION =
        Decimal("0.10") * persistence

    G5_BETA_DERIVATION =
        Decimal("0.90") * persistence

    G5_GAUSSIAN_FOURTH_MOMENT_COEFFICIENT =
        Decimal("1.02")

    G5_MAXIMUM_FOURTH_MOMENT_ADMISSIBLE_PERSISTENCE =
        Decimal("1") / sqrt(Decimal("1.02"))

    G5_ALPHA_VALUE = UNRESOLVED

    G5_BETA_VALUE = UNRESOLVED

    G5_L1_PERSISTENCE = Decimal("0.50")

    G5_L2_PERSISTENCE = Decimal("0.75")

    G5_L3_BOUNDARY_PROXIMAL_PERSISTENCE = Decimal("0.90")

    G5_L1_ALPHA =
        Decimal("0.05")

    G5_L1_BETA =
        Decimal("0.45")

    G5_L2_ALPHA =
        Decimal("0.075")

    G5_L2_BETA =
        Decimal("0.675")

    G5_L3_ALPHA =
        Decimal("0.09")

    G5_L3_BETA =
        Decimal("0.81")

    G5_L1_FOURTH_MOMENT_INDEX =
        Decimal("0.255")

    G5_L2_FOURTH_MOMENT_INDEX =
        Decimal("0.57375")

    G5_L3_FOURTH_MOMENT_INDEX =
        Decimal("0.8262")

    G5_PERSISTENCE_GRID_AUTHORITY =
        DETERMINISTIC_DESIGN_ENVELOPE

    G5_UNCONDITIONAL_VARIANCE_NORMALIZATION = UNRESOLVED

    G5_VARIANCE_INITIALIZATION = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No alpha share is selected.

No persistence value is selected.

No simulation is authorized.
