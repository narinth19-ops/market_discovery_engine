# Generation-2D M1 Dependence-Aware Construction Decision Surface

## Status

SCIENTIFIC DECISION SURFACE - PRE-CALIBRATION

The primary M1 confidence architecture is already frozen as:

    C3_DEPENDENCE_AWARE_MONTH_LEVEL_METHOD

Complete UTC calendar months are the stochastic evidence units.

This document does not select the exact dependence-aware construction.

It does not select a confidence level.

It does not select a numerical P3 risk-budget threshold.

It does not authorize calibration or evaluation.

## Scientific requirement

The selected construction must produce a prospectively defined one-sided upper
confidence bound for the true M1 capacity-exceedance rate while allowing serial
dependence across complete calendar months.

Minute-level IID inference is prohibited.

Method choice must not depend on which construction produces:

- the lowest upper confidence bound;
- the largest admissible P3 threshold;
- the shortest calibration horizon;
- the highest retained trade count;
- the best realized portfolio performance.

## Candidate constructions

### D1 - Deterministic small-bandwidth HAC

A prospectively frozen HAC construction using:

- complete-month observations;
- fixed kernel;
- fixed deterministic bandwidth rule;
- fixed reference law;
- no outcome-dependent bandwidth selection.

Status:

    D1_DETERMINISTIC_HAC = CANDIDATE

### D2 - Fixed-b HAC

A prospectively frozen fixed-b HAC construction with a separately validated
nonstandard reference law.

Status:

    D2_FIXED_B_HAC = CANDIDATE

### D3 - Block bootstrap

A dependence-aware bootstrap over the complete-month series.

It requires prospective authority for:

- block family;
- block length;
- boundary treatment;
- resample count;
- random-seed derivation;
- finite-sample correction.

Status:

    D3_BLOCK_BOOTSTRAP = CANDIDATE

### D4 - Self-normalized construction

A tuning-light or tuning-free self-normalized time-series construction.

Any use requires separate finite-horizon validation for this M1 estimand and
cannot inherit validity automatically from another experiment.

Status:

    D4_SELF_NORMALIZED = CANDIDATE

### D5 - Deterministic analytical bound

A non-stochastic conservative upper bound may be used only if a valid bound can
be proved for the actual Generation-2D dependence assumptions.

Status:

    D5_ANALYTICAL_BOUND = CANDIDATE_IF_JUSTIFIED

### D6 - Naive IID month inference

Assuming independent calendar months without scientific authority is prohibited.

Status:

    D6_NAIVE_MONTH_IID = PROHIBITED

### D7 - Result-dependent construction selection

Running multiple constructions and selecting the most favorable result is
prohibited.

Status:

    D7_RESULT_DEPENDENT_SELECTION = PROHIBITED

## Adjudication criteria

The exact construction must be selected prospectively using:

1. estimand compatibility;
2. allowance for serial dependence;
3. finite-horizon validity;
4. tuning-parameter burden;
5. deterministic reproducibility;
6. calibration-validation burden;
7. fail-closed behavior under degenerate evidence;
8. resistance to result-dependent adaptation.

Existing inference authority from other scientific experiments may inform the
comparison but does not automatically transfer to Generation-2D.

## Current authority

    M1_DEPENDENCE_AWARE_CONSTRUCTION = UNRESOLVED

    M1_CONFIDENCE_LEVEL = UNRESOLVED

    CALIBRATION_MONTH_COUNT = UNRESOLVED

    CALIBRATION_MINIMUM_SUPPORTED_MONTHS = UNRESOLVED

    P3_NUMERICAL_RISK_BUDGET_LIMIT = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED
