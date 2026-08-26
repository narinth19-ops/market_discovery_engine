# Generation-2D M1 D1 G4 Heteroskedasticity Decision Surface

## Status

DESIGN DECISION SURFACE - G4 NUMERICAL PARAMETERS UNRESOLVED

G4 is a mandatory synthetic-validation generator family.

This document defines admissible heteroskedastic constructions and qualitative
parameter structure.

It does not select numerical variance contrasts.

It does not authorize synthetic execution.

## Scientific objective

G4 must test D1 finite-horizon coverage when month-level variance is not
constant while preserving:

- finite fourth moments;
- prospectively frozen structure;
- no Generation-2C fitting;
- no future P3 fitting;
- deterministic reproducibility.

## Candidate variance-pattern forms

### H1 - Deterministic alternating variance

    G4_FORM_H1_ALTERNATING_VARIANCE = PRIMARY_FORM

Variance alternates prospectively between lower and higher levels across the
calendar lattice.

Strengths:

- deterministic;
- highly reproducible;
- directly challenges non-constant variance;
- no regime-length estimation required.

### H2 - Deterministic blockwise variance

    G4_FORM_H2_BLOCKWISE_VARIANCE = SECONDARY_PATTERN_DIAGNOSTIC

The horizon is partitioned into prospectively frozen low-variance and
high-variance blocks.

Strength:

- represents persistent heteroskedastic episodes.

Weakness:

- requires an additional block-layout decision.

### H3 - Prospectively stochastic variance states

    G4_FORM_H3_STOCHASTIC_VARIANCE_STATE = DEFERRED_TO_G5

Variance states follow a separately frozen stochastic process.

Weakness:

- materially enlarges generator and parameter authority;
- overlaps conceptually with G5 volatility clustering.

### H4 - Market-fitted heteroskedasticity

    G4_FORM_H4_MARKET_FITTED = PROHIBITED

### H5 - Result-dependent form selection

    G4_FORM_H5_RESULT_DEPENDENT = PROHIBITED

## Variance-scale normalization

To isolate heteroskedastic structure from overall scale, the later primary G4
construction should preserve a prospectively normalized average variance.

Candidate normalization:

    G4_AVERAGE_VARIANCE_NORMALIZATION = UNIT_AVERAGE_VARIANCE

No numerical low/high variance values are selected here.

## Variance-contrast levels

The later grid must contain:

    G4_L1_INTERIOR_VARIANCE_CONTRAST = REQUIRED

    G4_L2_ADVERSE_VARIANCE_CONTRAST = REQUIRED

The ordering must satisfy:

    G4_L1_VARIANCE_CONTRAST
        <
    G4_L2_VARIANCE_CONTRAST

with both values prospectively frozen.

Exact contrast values remain unresolved.

## Pattern authority

Primary scientific preference:

    H1 = STRONGEST_PRIMARY_CANDIDATE

Reason:

- isolates deterministic heteroskedasticity cleanly;
- avoids introducing persistence-state estimation;
- leaves volatility clustering to the separate mandatory G5 family.

Secondary:

    H2 = SECONDARY_PATTERN_CANDIDATE

Deferred:

    H3 = DEFERRED_TO_G5_STYLE_DEPENDENCE

H4 and H5 are prohibited.

No form is selected by this document.

## Current disposition

    G4_GENERATOR_FORM = H1_ALTERNATING_VARIANCE

    G4_FORM_H1_ALTERNATING_VARIANCE = PRIMARY_FORM

    G4_FORM_H2_BLOCKWISE_VARIANCE = SECONDARY_PATTERN_DIAGNOSTIC

    G4_FORM_H3_STOCHASTIC_VARIANCE_STATE = DEFERRED_TO_G5

    G4_FORM_H4_MARKET_FITTED = PROHIBITED

    G4_FORM_H5_RESULT_DEPENDENT = PROHIBITED

    G4_AVERAGE_VARIANCE_NORMALIZATION = UNIT_AVERAGE_VARIANCE

    G4_AVERAGE_VARIANCE_IDENTITY =
        (variance_low + variance_high) / Decimal("2") == Decimal("1")

    G4_LOW_VARIANCE_VALUE = UNRESOLVED

    G4_HIGH_VARIANCE_VALUE = UNRESOLVED

    G4_VARIANCE_CONTRAST_DEFINITION = HIGH_TO_LOW_VARIANCE_RATIO

    G4_VARIANCE_CONTRAST_SYMBOL = r

    G4_VARIANCE_CONTRAST_DOMAIN =
        r > Decimal("1")

    G4_LOW_VARIANCE_DERIVATION =
        Decimal("2") / (Decimal("1") + r)

    G4_HIGH_VARIANCE_DERIVATION =
        (Decimal("2") * r) / (Decimal("1") + r)

    G4_VARIANCE_PAIR_AUTHORITY =
        DETERMINISTIC_DERIVED_FROM_CONTRAST

    G4_L1_VARIANCE_CONTRAST = Decimal("2")

    G4_L2_VARIANCE_CONTRAST = Decimal("4")

    G4_VARIANCE_PATTERN = UNRESOLVED

    G4_L1_LOW_VARIANCE =
        Decimal("2") / Decimal("3")

    G4_L1_HIGH_VARIANCE =
        Decimal("4") / Decimal("3")

    G4_L2_LOW_VARIANCE =
        Decimal("2") / Decimal("5")

    G4_L2_HIGH_VARIANCE =
        Decimal("8") / Decimal("5")

    G4_L1_VARIANCE_PAIR_IDENTITY =
        (Decimal("2") / Decimal("3"), Decimal("4") / Decimal("3"))

    G4_L2_VARIANCE_PAIR_IDENTITY =
        (Decimal("2") / Decimal("5"), Decimal("8") / Decimal("5"))

    G4_VARIANCE_PAIR_SELECTION_AUTHORITY =
        DETERMINISTIC_FROM_FROZEN_CONTRAST_AND_UNIT_AVERAGE_VARIANCE

    D1_SYNTHETIC_PARAMETER_GRID = UNRESOLVED

    D1_SYNTHETIC_GRID_CARDINALITY = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No numerical variance contrast is selected.

No simulation is authorized.
