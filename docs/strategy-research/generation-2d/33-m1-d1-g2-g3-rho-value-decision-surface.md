# Generation-2D M1 D1 G2/G3 Rho Value Decision Surface

## Status

DESIGN DECISION SURFACE - NUMERICAL RHO VALUES UNRESOLVED

The primary G2/G3 generator form is:

    A1_GAUSSIAN_AR1

The primary initialization is:

    I1_EXACT_STATIONARY

The primary scale semantics are:

    S2_FIXED_STATIONARY_MARGINAL_VARIANCE

The stationary variance normalization is:

    N1_UNIT_STATIONARY_VARIANCE

Innovation variance is derived deterministically as:

    innovation_variance =
        Decimal("1") - rho^2

This document defines the authority and qualitative structure for later rho
values.

It does not select numerical rho values.

It does not authorize synthetic execution.

## Admissible mathematical domain

For the stationary Gaussian AR(1) primary generator:

    abs(rho) < 1

must hold for every in-envelope coverage-bearing cell.

Values at or beyond the stationary boundary are not valid primary
coverage-bearing AR(1) cells.

## G2 positive-rho structure

G2 must include:

    G2_RHO_L1_INTERIOR = REQUIRED

    G2_RHO_L2_ADVERSE_IN_ENVELOPE = REQUIRED

    G2_RHO_L3_BOUNDARY_PROXIMAL = REQUIRED

The ordering must satisfy:

    Decimal("0") < G2_RHO_L1 < G2_RHO_L2 < G2_RHO_L3 < Decimal("1")

The exact numerical values remain unresolved.

## G3 negative-rho structure

G3 must include:

    G3_RHO_L1_INTERIOR = REQUIRED

    G3_RHO_L2_ADVERSE_IN_ENVELOPE = REQUIRED

    G3_RHO_L3_BOUNDARY_PROXIMAL = REQUIRED

The ordering by absolute dependence strength must satisfy:

    Decimal("0") < abs(G3_RHO_L1)
                 < abs(G3_RHO_L2)
                 < abs(G3_RHO_L3)
                 < Decimal("1")

with:

    G3_RHO_L1 < Decimal("0")
    G3_RHO_L2 < Decimal("0")
    G3_RHO_L3 < Decimal("0")

The exact numerical values remain unresolved.

## Symmetry decision

Positive and negative dependence may be represented using matched absolute rho
levels:

    abs(G2_RHO_Lj) = abs(G3_RHO_Lj)

for j in L1, L2, L3.

This would isolate the sign of serial dependence while holding absolute
persistence magnitude fixed.

Current status:

    G2_G3_RHO_ABSOLUTE_LEVEL_SYMMETRY = FROZEN_MATCHED_ABSOLUTE_LEVELS

No symmetry rule is selected yet.

## Value-authority classes

Permitted primary authority:

    RHO_V2_DETERMINISTIC_INTERIOR_LEVELS =
        CANDIDATE

    RHO_V3_STATIONARY_BOUNDARY_PROXIMAL_LEVEL =
        CANDIDATE

Supplementary authority:

    RHO_V1_EXTERNAL_SCIENTIFIC_REFERENCE =
        SUPPLEMENTARY_ONLY

Prohibited:

    GENERATION_2C_RHO_FITTING =
        PROHIBITED

    P3_CALIBRATION_RHO_FITTING =
        PROHIBITED

    SYNTHETIC_RESULT_DEPENDENT_RHO_SELECTION =
        PROHIBITED

## Boundary-proximal semantics

L3 must be meaningfully closer to the stationary boundary than L2.

However, L3 must not be chosen so close to abs(rho)=1 that:

- numerical behavior dominates the intended validation question;
- finite-horizon paths effectively become near-nonstationary unless that
  behavior is explicitly within the frozen scientific envelope;
- the value is selected merely to cause D1 failure.

Therefore:

    G2_RHO_L3_BOUNDARY_DISTANCE = Decimal("0.25")

    G3_RHO_L3_BOUNDARY_DISTANCE = Decimal("0.25")

## Cardinality

The primary AR(1) dependence grid currently requires exactly three qualitative
levels per sign:

    INTERIOR
    ADVERSE_IN_ENVELOPE
    BOUNDARY_PROXIMAL

Whether additional rho sensitivity cells are needed remains unresolved and
must not expand the primary decision family without separate authority.

## Current disposition

    G2_G3_RHO_VALUE_ARCHITECTURE =
        L1_INTERIOR_L2_ADVERSE_L3_BOUNDARY_PROXIMAL

    G2_G3_RHO_ABSOLUTE_LEVEL_SYMMETRY =
        FROZEN_MATCHED_ABSOLUTE_LEVELS

    G2_G3_RHO_L1_ABSOLUTE_VALUE = Decimal("0.25")

    G2_G3_RHO_L2_ABSOLUTE_VALUE = Decimal("0.50")

    G2_G3_RHO_L3_ABSOLUTE_VALUE = Decimal("0.75")

    G2_RHO_Lj_SIGN_RULE = POSITIVE

    G3_RHO_Lj_SIGN_RULE = NEGATIVE

    G2_RHO_L1_VALUE = Decimal("0.25")

    G2_RHO_L2_VALUE = Decimal("0.50")

    G2_RHO_L3_VALUE = Decimal("0.75")

    G3_RHO_L1_VALUE = Decimal("-0.25")

    G3_RHO_L2_VALUE = Decimal("-0.50")

    G3_RHO_L3_VALUE = Decimal("-0.75")

    G2_RHO_L3_BOUNDARY_DISTANCE = Decimal("0.25")

    G3_RHO_L3_BOUNDARY_DISTANCE = Decimal("0.25")

    G2_AR1_COEFFICIENT_VALUES = [Decimal("0.25"), Decimal("0.50"), Decimal("0.75")]

    G3_AR1_COEFFICIENT_VALUES = [Decimal("-0.25"), Decimal("-0.50"), Decimal("-0.75")]

    D1_SYNTHETIC_GRID_CARDINALITY = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    M1_CONFIDENCE_LEVEL = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No numerical rho value is selected.

No simulation is authorized.
