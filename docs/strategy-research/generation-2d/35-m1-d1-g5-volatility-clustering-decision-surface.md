# Generation-2D M1 D1 G5 Volatility-Clustering Decision Surface

## Status

DESIGN DECISION SURFACE - G5 GENERATOR FORM AND NUMERICAL PARAMETERS UNRESOLVED

G5 is a mandatory synthetic-validation generator family.

Its purpose is distinct from G4.

G4 tests deterministic heteroskedasticity.

G5 must test persistent stochastic variance dynamics while preserving the
frozen finite-fourth-moment scientific envelope.

This document does not select a generator form.

It does not select persistence values.

It does not authorize synthetic execution.

## Scientific objective

G5 must challenge D1 finite-horizon coverage under stochastic volatility
clustering with:

- prospectively frozen dynamics;
- finite fourth moments;
- deterministic parameter authority;
- no Generation-2C fitting;
- no future P3 fitting;
- no result-dependent refinement.

## Candidate generator forms

### V1 - GARCH(1,1)-type conditional variance process

    G5_FORM_V1_GARCH11 = PRIMARY_FORM

Generic structure:

    X_t =
        sigma_t * epsilon_t

    sigma_t^2 =
        omega
        + alpha * X_(t-1)^2
        + beta * sigma_(t-1)^2

with prospectively frozen innovation law and admissibility constraints.

Strengths:

- explicit volatility clustering;
- persistence has clear parameter semantics;
- standard low-dimensional construction;
- directly distinct from G4 deterministic alternation.

Scientific requirements:

- positivity;
- covariance-stationary variance where required;
- finite-fourth-moment condition;
- exact initialization semantics;
- deterministic scale normalization.

### V2 - Stochastic variance-state AR-type process

    G5_FORM_V2_STOCHASTIC_LOG_VARIANCE = SECONDARY_STOCHASTIC_VOLATILITY_CANDIDATE

Generic structure:

    h_t =
        phi * h_(t-1) + eta_t

with:

    sigma_t =
        deterministic_positive_transform(h_t)

and:

    X_t =
        sigma_t * epsilon_t

Strength:

- clean explicit persistence in latent volatility.

Weakness:

- introduces a latent-state innovation scale and transform;
- larger scientific authority surface than V1.

### V3 - Deterministic clustered variance blocks

    G5_FORM_V3_DETERMINISTIC_CLUSTER_BLOCKS = INSUFFICIENT_AS_PRIMARY

Strength:

- simple clustered high/low variance episodes.

Critical weakness:

- deterministic blocks do not represent stochastic volatility clustering;
- substantially overlaps G4/H2.

### V4 - Market-fitted volatility model

    G5_FORM_V4_MARKET_FITTED = PROHIBITED

No Generation-2C or future P3 data may fit the primary G5 volatility process.

### V5 - Result-dependent generator selection

    G5_FORM_V5_RESULT_DEPENDENT = PROHIBITED

## Scientific ordering

Current scientific ordering:

    V1 = STRONGEST_PRIMARY_CANDIDATE

    V2 = SECONDARY_STOCHASTIC_VOLATILITY_CANDIDATE

    V3 = INSUFFICIENT_AS_PRIMARY_G5

    V4 = PROHIBITED

    V5 = PROHIBITED

Reason:

G5 exists specifically to introduce stochastic persistent conditional variance.

A low-dimensional GARCH(1,1)-type process represents that object directly
without requiring the larger latent-process authority of V2.

No generator form is selected by this document.

## Required parameter dimensions

The eventual primary G5 generator must define:

    G5_PERSISTENCE = REQUIRED

    G5_VARIANCE_RESPONSE = REQUIRED

    G5_INNOVATION_SCALE = REQUIRED

    G5_VARIANCE_INITIALIZATION = REQUIRED

    G5_UNCONDITIONAL_VARIANCE_NORMALIZATION = REQUIRED

    G5_INNOVATION_DISTRIBUTION = REQUIRED

## Persistence semantics

For a GARCH(1,1)-type candidate, a natural persistence quantity is:

    persistence =
        alpha + beta

The exact admissibility and finite-fourth-moment constraints must be frozen
before numerical alpha/beta values are selected.

Therefore:

    G5_PERSISTENCE_DEFINITION = UNRESOLVED

    G5_L1_PERSISTENCE = UNRESOLVED

    G5_L2_PERSISTENCE = UNRESOLVED

    G5_L3_BOUNDARY_PROXIMAL_PERSISTENCE = UNRESOLVED

## Variance-response semantics

Persistence alone does not uniquely determine the GARCH dynamics.

The eventual grid must distinguish how much short-run variance response is
assigned to alpha versus beta.

Therefore:

    G5_VARIANCE_RESPONSE_DEFINITION = UNRESOLVED

    G5_ALPHA_BETA_ALLOCATION_RULE = UNRESOLVED

## Scale normalization

G5 must not confound persistence with unconditional variance scale.

Candidate primary principle:

    G5_UNIT_UNCONDITIONAL_VARIANCE = CANDIDATE

No normalization is selected yet.

## Initialization

Finite-horizon volatility initialization is scientifically material.

Candidate classes:

    G5_INIT_EXACT_STATIONARY = SECONDARY_IF_SEPARATELY_AUTHORIZED

    G5_INIT_UNCONDITIONAL_VARIANCE = PRIMARY_INITIALIZATION_RULE

    G5_INIT_FIXED_ARBITRARY_STATE = SECONDARY_INITIALIZATION_SENSITIVITY

    G5_INIT_MARKET_FITTED = PROHIBITED

    G5_INIT_RESULT_DEPENDENT = PROHIBITED

No initialization rule is selected.

## Current disposition

    G5_GENERATOR_FORM = V1_GARCH11

    G5_FORM_V1_GARCH11 = PRIMARY_FORM

    G5_FORM_V2_STOCHASTIC_LOG_VARIANCE = SECONDARY_STOCHASTIC_VOLATILITY_CANDIDATE

    G5_FORM_V3_DETERMINISTIC_CLUSTER_BLOCKS = INSUFFICIENT_AS_PRIMARY

    G5_FORM_V4_MARKET_FITTED = PROHIBITED

    G5_FORM_V5_RESULT_DEPENDENT = PROHIBITED

    G5_PERSISTENCE_DEFINITION = UNRESOLVED

    G5_VARIANCE_RESPONSE_DEFINITION = UNRESOLVED

    G5_ALPHA_BETA_ALLOCATION_RULE = UNRESOLVED

    G5_L1_PERSISTENCE = UNRESOLVED

    G5_L2_PERSISTENCE = UNRESOLVED

    G5_L3_BOUNDARY_PROXIMAL_PERSISTENCE = UNRESOLVED

    G5_UNCONDITIONAL_VARIANCE_NORMALIZATION = UNIT_UNCONDITIONAL_VARIANCE

    G5_UNCONDITIONAL_VARIANCE_TARGET =
        Decimal("1")

    G5_OMEGA_DERIVATION =
        Decimal("1") - persistence

    G5_L1_OMEGA =
        Decimal("0.50")

    G5_L2_OMEGA =
        Decimal("0.25")

    G5_L3_OMEGA =
        Decimal("0.10")

    G5_OMEGA_AUTHORITY =
        DETERMINISTIC_DERIVED_FROM_UNIT_UNCONDITIONAL_VARIANCE_AND_PERSISTENCE

    G5_UNCONDITIONAL_VARIANCE_TARGET =
        Decimal("1")

    G5_OMEGA_DERIVATION =
        Decimal("1") - persistence

    G5_L1_OMEGA =
        Decimal("0.50")

    G5_L2_OMEGA =
        Decimal("0.25")

    G5_L3_OMEGA =
        Decimal("0.10")

    G5_OMEGA_AUTHORITY =
        DETERMINISTIC_DERIVED_FROM_UNIT_UNCONDITIONAL_VARIANCE_AND_PERSISTENCE

    G5_VARIANCE_INITIALIZATION = UNCONDITIONAL_VARIANCE_STATE

    G5_INNOVATION_DISTRIBUTION = UNRESOLVED

    G5_INITIAL_CONDITIONAL_VARIANCE =
        Decimal("1")

    G5_INITIALIZATION_AUTHORITY =
        DETERMINISTIC_FROM_UNIT_UNCONDITIONAL_VARIANCE

    G5_INITIALIZATION_BURN_IN =
        NOT_USED_IN_PRIMARY_G5

    G5_STARTUP_TRANSIENT_ROLE =
        SECONDARY_DIAGNOSTIC_ONLY

    D1_SYNTHETIC_PARAMETER_GRID = UNRESOLVED

    D1_SYNTHETIC_GRID_CARDINALITY = UNRESOLVED

    D1_SYNTHETIC_REPLICATION_COUNT = UNRESOLVED

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    M1_CONFIDENCE_LEVEL = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No numerical G5 parameter is selected.

No simulation is authorized.
