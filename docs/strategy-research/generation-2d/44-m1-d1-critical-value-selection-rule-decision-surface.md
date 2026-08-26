# Generation-2D M1 D1 Critical-Value Selection Rule Decision Surface

## Status

DESIGN DECISION SURFACE - D1 CRITICAL-VALUE SELECTION RULE UNRESOLVED

The D1 finite-horizon validation architecture is frozen through:

    D1_SYNTHETIC_GRID_CARDINALITY = 20

    D1_SYNTHETIC_HORIZON_SET = {36}

    D1_BANDWIDTH_VALUE = 3

    D1_SYNTHETIC_REPLICATION_COUNT =
        50000_PER_PRIMARY_CELL

    D1_SYNTHETIC_RNG_ALGORITHM =
        NUMPY_PCG64

    D1_SYNTHETIC_MASTER_SEED =
        1

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE =
        C2_BINOMIAL_LOWER_BOUND

    D1_COVERAGE_MC_METHOD =
        M1_CLOPPER_PEARSON

    D1_SYNTHETIC_MC_MULTIPLICITY_RULE =
        MC_F2_BONFERRONI_FAMILYWISE

This document defines how a finite-horizon critical value may eventually be
selected.

It does not select a critical value.

M1_CONFIDENCE_LEVEL is frozen prospectively at Decimal("0.99") by the
subsequent confidence-level adjudication.

It does not authorize synthetic execution.

## Scientific constraint

The critical-value rule must be frozen before synthetic outcomes are inspected.

The following is prohibited:

    run many candidate critical values
        ->
    inspect coverage
        ->
    choose the smallest value that passes

because that would make the decision rule itself result-dependent.

The validation run must evaluate a prospectively defined critical-value
construction.

## Candidate selection architectures

### K1 - Predeclared analytical critical value

    D1_CRITICAL_RULE_K1_PREDECLARED_ANALYTICAL =
        CANDIDATE_IF_ANALYTIC_AUTHORITY_EXISTS

Example:

    standard-normal quantile at the frozen scientific confidence level.

Strength:
- fully prospective.

Critical weakness:
- the repository has already established that normal-reference adequacy at
  T=36 cannot be assumed;
- no accepted Generation-2D analytical finite-horizon law currently exists.

Disposition:

    NOT_CURRENTLY_AUTHORIZED

### K2 - Independent synthetic calibration sample plus locked validation sample

    D1_CRITICAL_RULE_K2_SPLIT_SYNTHETIC_CALIBRATION_VALIDATION =
        PRIMARY_CRITICAL_VALUE_ARCHITECTURE

Architecture:

1. use a prospectively frozen calibration stream/domain to estimate the
   finite-horizon critical value;
2. freeze that derived critical value;
3. evaluate coverage on an independently seeded validation stream/domain;
4. apply the already frozen 19-cell Clopper-Pearson / Bonferroni acceptance
   rule to validation only.

Strengths:
- avoids using the same synthetic draws both to choose and certify the
  critical value;
- directly addresses the finite-horizon law;
- preserves prospective validation;
- makes the critical value data-derived from synthetic null authority without
  becoming result-dependent on the certification sample.

Weakness:
- requires a second independently namespaced RNG domain;
- requires separate calibration replication authority;
- requires an exact quantile/aggregation rule.

Disposition:

    STRONGEST PRIMARY CANDIDATE

### K3 - Same-sample calibration and certification

    D1_CRITICAL_RULE_K3_SAME_SAMPLE_CALIBRATION_AND_VALIDATION =
        CANDIDATE

Critical weakness:
- the same Monte Carlo outcomes would both determine and certify the critical
  value;
- coverage certification would be optimistically coupled to calibration.

Disposition:

    PROHIBITED_FOR_PRIMARY

### K4 - Minimum passing critical value over the certification sample

    D1_CRITICAL_RULE_K4_MINIMUM_PASSING_VALUE =
        PROHIBITED

Reason:
- explicitly result-dependent.

### K5 - Post-hoc critical-value inflation until all cells pass

    D1_CRITICAL_RULE_K5_POST_HOC_INFLATION =
        PROHIBITED

## Calibration target architecture

Under K2, the critical value should be derived from a frozen synthetic
calibration distribution before independent certification.

Candidate aggregation rules:

### Q1 - Worst-cell quantile

For each ordinary primary cell:

    estimate the frozen upper-tail quantile of the D1 studentized statistic

Then define:

    D1 critical value =
        maximum of the 19 cell-specific calibration quantiles

Strength:
- one universal critical value covers the worst preregistered ordinary cell;
- directly aligned with the all-cells-must-pass architecture;
- does not average away an adverse cell.

Disposition:

    STRONGEST PRIMARY CANDIDATE

### Q2 - Pooled quantile across all cells

    D1_CRITICAL_RULE_Q2_POOLED_QUANTILE =
        CANDIDATE

Critical weakness:
- easy cells can dilute adverse cells.

Disposition:

    PROHIBITED_FOR_PRIMARY

### Q3 - Average of cell-specific quantiles

    D1_CRITICAL_RULE_Q3_AVERAGE_CELL_QUANTILES =
        PROHIBITED_FOR_PRIMARY

## Exact calibration quantile rule

The empirical quantile convention must be separately frozen.

Candidates include:

    deterministic order-statistic upper quantile;
    conservative finite-sample order-statistic rule.

Interpolation between neighboring observations is not automatically
authoritative.

Therefore:

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_VALIDATION_RELATION =
        INDEPENDENT_STREAM_DOMAINS

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_SAMPLE_ROLE =
        DERIVE_LOCKED_CRITICAL_VALUE_ONLY

    D1_SYNTHETIC_VALIDATION_SAMPLE_ROLE =
        CERTIFY_LOCKED_CRITICAL_VALUE_ONLY

    D1_SYNTHETIC_CALIBRATION_VALIDATION_DRAW_REUSE =
        PROHIBITED

    D1_SYNTHETIC_CALIBRATION_VALIDATION_NAMESPACE_REUSE =
        PROHIBITED

    D1_SYNTHETIC_CRITICAL_VALUE_CELL_AGGREGATION =
        MAXIMUM_OF_19_ORDINARY_CELL_CALIBRATION_QUANTILES

    D1_SYNTHETIC_CRITICAL_VALUE_BOUNDARY_CELL_ROLE =
        G8_EXACT_ZERO_EXCLUDED_FROM_QUANTILE_AGGREGATION

    D1_SYNTHETIC_CRITICAL_VALUE_POST_VALIDATION_CHANGE =
        PROHIBITED

    D1_SYNTHETIC_CRITICAL_VALUE_RECALIBRATION_AFTER_VALIDATION =
        PROHIBITED

    D1_SYNTHETIC_CRITICAL_VALUE_QUANTILE_RULE =
        CEILING_EMPIRICAL_ORDER_STATISTIC

## Independent stream requirement

K2 requires distinct numerical domains:

    CALIBRATION_STREAM_DOMAIN
    VALIDATION_STREAM_DOMAIN

They must:

- share the same frozen generator semantics;
- share the same 20-cell inventory;
- share T=36 and bandwidth=3;
- use independent deterministic seed namespaces;
- never reuse draws between calibration and validation.

Therefore:

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_REPLICATION_COUNT_PER_CELL =
        100000

    D1_SYNTHETIC_CRITICAL_VALUE_ORDINARY_CALIBRATION_CELL_COUNT =
        19

    D1_SYNTHETIC_CRITICAL_VALUE_TOTAL_CALIBRATION_PATH_COUNT =
        1900000

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_EMPIRICAL_PROBABILITY_RESOLUTION =
        Decimal("1") / Decimal("100000")

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_STOPPING_RULE =
        FIXED_COUNT_NO_EARLY_STOPPING

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_COUNT_AUTHORITY =
        FIXED_PROSPECTIVE_TAIL_RESOLUTION

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_RESULT_DEPENDENT_EXTENSION =
        PROHIBITED

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_RESULT_DEPENDENT_EARLY_STOP =
        PROHIBITED

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_VALID_STATISTIC_REQUIRED_PER_CELL =
        100000

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_SEED_NAMESPACE =
        MDE_GENERATION_2D_D1_CRITICAL_VALUE_CALIBRATION_CELL_SEED_V1

    D1_SYNTHETIC_VALIDATION_SEED_NAMESPACE =
        MDE_GENERATION_2D_D1_SYNTHETIC_CELL_SEED_V1

The existing validation namespace must not be repurposed for critical-value
calibration.

## Calibration replication authority

The existing:

    50000_PER_PRIMARY_CELL

is frozen for certification.

It does not automatically authorize the same count for critical-value
calibration.

Therefore:

    D1_SYNTHETIC_CRITICAL_VALUE_RANK_RULE =
        ceil(
            N_calibration
            * M1_CONFIDENCE_LEVEL
        )

    D1_SYNTHETIC_CRITICAL_VALUE_ORDER_STATISTIC_INDEXING =
        ONE_BASED_RANK_TO_ZERO_BASED_INDEX_MINUS_ONE

    D1_SYNTHETIC_CRITICAL_VALUE_CELL_RULE =
        SORT_ASCENDING_THEN_SELECT_RANK_MINUS_ONE

    D1_SYNTHETIC_CRITICAL_VALUE_INTERPOLATION =
        PROHIBITED

    D1_SYNTHETIC_CRITICAL_VALUE_FLOOR_RANK =
        PROHIBITED_FOR_PRIMARY

    D1_SYNTHETIC_CRITICAL_VALUE_RANK_DOMAIN =
        Decimal("1") <= rank <= N_calibration

    D1_SYNTHETIC_CRITICAL_VALUE_INVALID_RANK_BEHAVIOR =
        FAIL_CLOSED

    D1_SYNTHETIC_CRITICAL_VALUE_QUANTILE_AUTHORITY =
        DETERMINISTIC_EMPIRICAL_ORDER_STATISTIC

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_FAIL_CLOSED_ELIGIBILITY =
        ZERO_FAIL_CLOSED_REPLICATIONS_REQUIRED_PER_ORDINARY_CELL

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_VALID_STATISTIC_COUNT_RULE =
        VALID_FINITE_STATISTIC_COUNT_MUST_EQUAL_N_CALIBRATION

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_DROP_FAILED_REPLICATIONS =
        PROHIBITED

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_INFINITY_SUBSTITUTION =
        PROHIBITED

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_CELL_INVALIDATION_RULE =
        ANY_FAIL_CLOSED_REPLICATION_INVALIDATES_CELL

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_FAMILY_RULE =
        ALL_19_ORDINARY_CALIBRATION_CELLS_MUST_BE_ELIGIBLE

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_FAIL_CLOSED_ROLE =
        INVALIDATES_CALIBRATION_NOT_QUANTILE_OBSERVATION

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_EFFECTIVE_N_RULE =
        EFFECTIVE_N_MUST_EQUAL_FROZEN_N_CALIBRATION

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_RESULT_DEPENDENT_N =
        PROHIBITED

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_BOUNDARY_CELL_EXCLUSION =
        G8_EXACT_ZERO_EXCLUDED_BY_DESIGN

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_REPLICATION_COUNT =
        100000_PER_ORDINARY_CELL

## Relationship to scientific confidence

The target upper-tail probability depends on:

    M1_CONFIDENCE_LEVEL

which is frozen prospectively at Decimal("0.99").

Therefore the exact one-based calibration rank is 99000 and the zero-based
selection index is 98999.

The dependency is:

    M1_CONFIDENCE_LEVEL
        ->
    target calibration quantile
        ->
    independently calibrated critical value
        ->
    locked validation certification

## Current disposition

    D1_SYNTHETIC_CRITICAL_VALUE_SELECTION_RULE =
        K2_SPLIT_SYNTHETIC_CALIBRATION_VALIDATION

    D1_CRITICAL_RULE_K1_PREDECLARED_ANALYTICAL =
        NOT_CURRENTLY_AUTHORIZED

    D1_CRITICAL_RULE_K2_SPLIT_SYNTHETIC_CALIBRATION_VALIDATION =
        PRIMARY_CRITICAL_VALUE_ARCHITECTURE

    D1_CRITICAL_RULE_K3_SAME_SAMPLE_CALIBRATION_AND_VALIDATION =
        PROHIBITED_FOR_PRIMARY

    D1_CRITICAL_RULE_K4_MINIMUM_PASSING_VALUE =
        PROHIBITED

    D1_CRITICAL_RULE_K5_POST_HOC_INFLATION =
        PROHIBITED

    D1_SYNTHETIC_CRITICAL_VALUE_AGGREGATION_RULE =
        Q1_WORST_CELL_QUANTILE

    D1_CRITICAL_RULE_Q1_WORST_CELL_QUANTILE =
        PRIMARY_AGGREGATION_RULE

    D1_CRITICAL_RULE_Q2_POOLED_QUANTILE =
        PROHIBITED_FOR_PRIMARY

    D1_CRITICAL_RULE_Q3_AVERAGE_CELL_QUANTILES =
        PROHIBITED_FOR_PRIMARY

    D1_SYNTHETIC_CRITICAL_VALUE_QUANTILE_RULE =
        CEILING_EMPIRICAL_ORDER_STATISTIC

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_REPLICATION_COUNT =
        100000_PER_ORDINARY_CELL

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_SEED_NAMESPACE =
        MDE_GENERATION_2D_D1_CRITICAL_VALUE_CALIBRATION_CELL_SEED_V1

    D1_CRITICAL_VALUE =
        UNRESOLVED

    M1_CONFIDENCE_LEVEL =
        Decimal("0.99")

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_ORDER_STATISTIC_RANK =
        99000

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_ZERO_BASED_INDEX =
        98999

    P3_CALIBRATION_EXECUTION =
        NOT_AUTHORIZED

    GENERATION_2D_EVALUATION =
        NOT_AUTHORIZED

The split synthetic calibration/validation architecture and its independent
seed domains are selected prospectively.

No critical value is selected.

No simulation is authorized.
