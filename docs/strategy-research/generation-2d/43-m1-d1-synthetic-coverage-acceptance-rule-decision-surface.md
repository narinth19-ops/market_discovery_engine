# Generation-2D M1 D1 Synthetic Coverage Acceptance Rule Decision Surface

## Status

DESIGN DECISION SURFACE - SYNTHETIC COVERAGE ACCEPTANCE RULE UNRESOLVED

The D1 synthetic validation design is now frozen with:

    D1_SYNTHETIC_GRID_CARDINALITY = 20

    D1_SYNTHETIC_HORIZON_SET = {36}

    D1_BANDWIDTH_VALUE = 3

    D1_SYNTHETIC_REPLICATION_COUNT =
        50000_PER_PRIMARY_CELL

    D1_SYNTHETIC_MASTER_SEED =
        1

    D1_SYNTHETIC_RNG_ALGORITHM =
        NUMPY_PCG64

This document defines the admissible architecture for deciding whether a
candidate finite-horizon D1 reference law has sufficient one-sided coverage.

It does not select a confidence level.

It does not select a critical value.

It does not authorize synthetic execution.

## Scientific objective

The synthetic validation must determine whether one prospectively defined D1
critical-value construction provides adequate one-sided coverage across every
decision-bearing primary generator cell.

The acceptance rule must:

- be frozen before synthetic outcomes are observed;
- apply to every required primary cell;
- account explicitly for Monte Carlo uncertainty;
- fail closed for the mandatory G8 exact-zero boundary;
- prohibit deletion of adverse cells;
- prohibit post-hoc critical-value inflation;
- prohibit result-dependent redefinition of the target coverage.

## Candidate acceptance architectures

### C1 - Point-estimate-only coverage rule

    D1_COVERAGE_C1_POINT_ESTIMATE_ONLY = CANDIDATE

Example:

    empirical_coverage >= nominal_coverage

Strength:
- simple.

Critical weakness:
- ignores Monte Carlo error;
- a cell can pass or fail because of simulation noise near the boundary;
- unsuitable for a decision-bearing numerical certification.

Disposition:

    INSUFFICIENT_AS_PRIMARY

### C2 - One-sided Monte Carlo lower confidence bound

    D1_COVERAGE_C2_BINOMIAL_LOWER_BOUND = CANDIDATE

For each non-fail-closed primary cell:

    successes =
        number of replications whose upper confidence bound covers the
        synthetic null truth

    N =
        50000

Compute a prospectively frozen one-sided lower confidence bound for the true
coverage probability.

Accept the cell only if:

    coverage_lower_bound
        >= required_nominal_coverage

Strengths:
- explicitly accounts for Monte Carlo uncertainty;
- converts simulation noise into a fail-closed decision;
- cell-level semantics are independently reproducible;
- compatible with fixed replication count.

Disposition:

    STRONGEST PRIMARY CANDIDATE

### C3 - Aggregate average coverage across cells

    D1_COVERAGE_C3_AVERAGE_ACROSS_CELLS = CANDIDATE

Example:

    mean(cell_coverage) >= nominal_coverage

Critical weakness:
- allows overcoverage in easy cells to compensate for undercoverage in an
  adverse cell;
- inconsistent with the purpose of the 20-cell stress inventory.

Disposition:

    PROHIBITED_FOR_PRIMARY_ACCEPTANCE

### C4 - Worst observed point coverage

    D1_COVERAGE_C4_MINIMUM_POINT_ESTIMATE = CANDIDATE

Strength:
- recognizes the worst cell.

Weakness:
- still ignores Monte Carlo uncertainty.

Disposition:

    SECONDARY_DIAGNOSTIC_ONLY

### C5 - Result-dependent cell removal or critical-value adjustment

    D1_COVERAGE_C5_RESULT_DEPENDENT_REPAIR = PROHIBITED

## Family-wise primary rule

The primary D1 validation must be conjunctive across all decision-bearing
non-boundary cells.

Therefore candidate family semantics are:

    D1_PRIMARY_COVERAGE_FAMILY_RULE =
        ALL_REQUIRED_NON_BOUNDARY_PRIMARY_CELLS_MUST_PASS

No averaging across cells is allowed.

No adverse cell may be removed after inspection.

## G8 exact-zero boundary treatment

The G8 exact-zero-LRV cell has a different scientific role.

For:

    G8_MA1_LRV_0_FAIL_CLOSED

the correct validation target is not nominal coverage.

The required outcome is:

    FAIL_CLOSED

Therefore:

    G8_EXACT_ZERO_CELL_ACCEPTANCE_RULE =
        EVERY_REPLICATION_REQUIRING_INVALID_NONPOSITIVE_VARIANCE_MUST_FAIL_CLOSED

The exact implementation-level counting semantics remain unresolved.

The G8 boundary cell must not be pooled with ordinary coverage cells.

## Monte Carlo uncertainty method

Candidate methods for C2:

### M1 - Exact Clopper-Pearson lower bound

    D1_COVERAGE_MC_METHOD_M1_CLOPPER_PEARSON = CANDIDATE

Strengths:
- exact binomial finite-sample coverage;
- no asymptotic approximation;
- deterministic.

Weakness:
- conservative.

### M2 - Wilson lower bound

    D1_COVERAGE_MC_METHOD_M2_WILSON = CANDIDATE

Strength:
- less conservative.

Weakness:
- approximate rather than exact.

### M3 - Normal approximation

    D1_COVERAGE_MC_METHOD_M3_NORMAL = NOT_PREFERRED

Reason:
- no need to introduce an asymptotic approximation when exact binomial
  inversion is available for N=50000.

Preliminary ordering:

    M1 = STRONGEST PRIMARY CANDIDATE

    M2 = SECONDARY CANDIDATE

    M3 = NOT_PREFERRED

## Monte Carlo confidence level

The confidence level used for the simulation-certification lower bound is a
numerical-certification parameter.

It is distinct from:

    M1_CONFIDENCE_LEVEL

which governs the eventual scientific one-sided D1 confidence bound.

Therefore:

    D1_SYNTHETIC_MC_CONFIDENCE_LEVEL = UNRESOLVED

It must be frozen separately.

## Multiplicity across primary cells

Because all required cells must pass, the numerical-certification lower bounds
could be interpreted either:

- cellwise at one fixed MC confidence level; or
- family-wise adjusted across the primary coverage cells.

This remains unresolved.

Candidate classes:

    D1_SYNTHETIC_MC_MULTIPLICITY_RULE = UNRESOLVED

    MC_F1_CELLWISE_FIXED_LEVEL = CANDIDATE

    MC_F2_BONFERRONI_FAMILYWISE = CANDIDATE

Result-dependent multiplicity selection is prohibited.

## Critical-value selection relationship

The coverage acceptance rule must not silently choose a critical value after
examining which value makes every cell pass.

Therefore:

    G8_EXACT_ZERO_CELL_REPLICATION_COUNT =
        50000

    G8_EXACT_ZERO_CELL_EXPECTED_ACCEPTED_STATISTIC_COUNT =
        Decimal("0")

    G8_EXACT_ZERO_CELL_EXPECTED_FAIL_CLOSED_COUNT =
        Decimal("50000")

    G8_EXACT_ZERO_CELL_SUCCESS_DEFINITION =
        REPLICATION_FAILS_CLOSED_WITHOUT_FINITE_ACCEPTED_D1_STATISTIC

    G8_EXACT_ZERO_CELL_FAMILY_DISPOSITION =
        PASS_ONLY_IF_ALL_REPLICATIONS_FAIL_CLOSED

    G8_EXACT_ZERO_CELL_PARTIAL_PASS =
        PROHIBITED

    G8_EXACT_ZERO_CELL_NUMERICAL_REPAIR =
        PROHIBITED

    G8_EXACT_ZERO_CELL_EPSILON_VARIANCE_FLOOR =
        PROHIBITED

    G8_EXACT_ZERO_CELL_ABSOLUTE_VALUE_VARIANCE_REPAIR =
        PROHIBITED

    G8_EXACT_ZERO_CELL_SIGN_FLIP_VARIANCE_REPAIR =
        PROHIBITED

    G8_EXACT_ZERO_CELL_RESULT_DEPENDENT_EXCLUSION =
        PROHIBITED

    G8_EXACT_ZERO_CELL_ACCEPTANCE_AUTHORITY =
        DETERMINISTIC_BOUNDARY_CERTIFICATION_NOT_BINOMIAL_COVERAGE

    D1_SYNTHETIC_CRITICAL_VALUE_SELECTION_RULE = UNRESOLVED

A later decision surface must define prospectively how the finite-horizon
critical value is calibrated.

## Current disposition

    D1_SYNTHETIC_COVERAGE_ACCEPTANCE_RULE = C2_BINOMIAL_LOWER_BOUND

    D1_COVERAGE_C1_POINT_ESTIMATE_ONLY =
        INSUFFICIENT_AS_PRIMARY

    D1_COVERAGE_C2_BINOMIAL_LOWER_BOUND =
        PRIMARY_ACCEPTANCE_ARCHITECTURE

    D1_COVERAGE_C3_AVERAGE_ACROSS_CELLS =
        PROHIBITED_FOR_PRIMARY_ACCEPTANCE

    D1_COVERAGE_C4_MINIMUM_POINT_ESTIMATE =
        SECONDARY_DIAGNOSTIC_ONLY

    D1_COVERAGE_C5_RESULT_DEPENDENT_REPAIR =
        PROHIBITED

    D1_PRIMARY_COVERAGE_FAMILY_RULE =
        ALL_19_ORDINARY_COVERAGE_CELLS_MUST_PASS

    D1_COVERAGE_MC_METHOD =
        M1_CLOPPER_PEARSON

    D1_COVERAGE_MC_METHOD_M1_CLOPPER_PEARSON =
        PRIMARY_MC_BOUND_METHOD

    D1_COVERAGE_MC_METHOD_M2_WILSON =
        SECONDARY_DIAGNOSTIC_ONLY

    D1_COVERAGE_MC_METHOD_M3_NORMAL =
        NOT_PREFERRED

    D1_SYNTHETIC_ORDINARY_COVERAGE_CELL_COUNT =
        19

    D1_SYNTHETIC_BOUNDARY_FAIL_CLOSED_CELL_COUNT =
        1

    D1_SYNTHETIC_TOTAL_PRIMARY_CERTIFICATION_CELL_COUNT =
        20

    D1_SYNTHETIC_MC_FAMILY_ERROR_BUDGET =
        Decimal("0.05")

    D1_SYNTHETIC_MC_CELL_ERROR_BUDGET =
        Decimal("0.05") / Decimal("19")

    D1_SYNTHETIC_MC_CELL_CONFIDENCE_LEVEL =
        Decimal("1") - (Decimal("0.05") / Decimal("19"))

    D1_SYNTHETIC_MC_ERROR_BUDGET_AUTHORITY =
        FIXED_PROSPECTIVE_NUMERICAL_CERTIFICATION_BUDGET

    D1_SYNTHETIC_MC_ERROR_BUDGET_ROLE =
        NUMERICAL_CERTIFICATION_ONLY

    D1_SYNTHETIC_MC_ERROR_BUDGET_SCIENTIFIC_CONFIDENCE_COUPLING =
        PROHIBITED

    D1_SYNTHETIC_MC_BOUND_SIDEDNESS =
        ONE_SIDED_LOWER

    D1_SYNTHETIC_COVERAGE_FAMILY_AGGREGATION =
        CONJUNCTIVE_NO_AVERAGING

    D1_SYNTHETIC_ADVERSE_CELL_REMOVAL =
        PROHIBITED

    D1_SYNTHETIC_POST_HOC_CRITICAL_VALUE_INFLATION =
        PROHIBITED

    D1_SYNTHETIC_RESULT_DEPENDENT_COVERAGE_TARGET =
        PROHIBITED

    D1_SYNTHETIC_MC_CONFIDENCE_LEVEL =
        Decimal("0.95")

    D1_SYNTHETIC_MC_MULTIPLICITY_RULE =
        MC_F2_BONFERRONI_FAMILYWISE

    MC_F1_CELLWISE_FIXED_LEVEL =
        SECONDARY_NUMERICAL_DIAGNOSTIC

    MC_F2_BONFERRONI_FAMILYWISE =
        PRIMARY_MC_MULTIPLICITY_ARCHITECTURE

    G8_EXACT_ZERO_CELL_ACCEPTANCE_RULE =
        ALL_50000_REPLICATIONS_MUST_FAIL_CLOSED

    D1_SYNTHETIC_CRITICAL_VALUE_SELECTION_RULE =
        UNRESOLVED

    D1_CRITICAL_VALUE =
        UNRESOLVED

    M1_CONFIDENCE_LEVEL =
        UNRESOLVED

    P3_CALIBRATION_EXECUTION =
        NOT_AUTHORIZED

    GENERATION_2D_EVALUATION =
        NOT_AUTHORIZED

No coverage acceptance rule is selected.

No simulation is authorized.
