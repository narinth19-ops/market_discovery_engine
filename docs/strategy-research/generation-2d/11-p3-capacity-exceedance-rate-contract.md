# Generation-2D P3 Capacity Exceedance Rate Contract

## Status

DESIGN CONTRACT - PRE-CALIBRATION METRIC AUTHORITY

This contract freezes the canonical semantics of the primary Generation-2D P3
calibration metric:

    CAPACITY_EXCEEDANCE_RATE

It does not select the numerical exceedance-rate target.

It does not select the numerical P3 risk-budget limit.

It does not authorize calibration execution.

It does not authorize Generation-2D evaluation.

## Governing calibration method

The frozen primary calibration method is:

    P3_THRESHOLD_CALIBRATION_METHOD =
        FIXED_EXCEEDANCE_RATE_TARGET

The frozen primary calibration metric is:

    P3_CALIBRATION_PRIMARY_METRIC =
        CAPACITY_EXCEEDANCE_RATE

The unresolved values remain:

    P3_CALIBRATION_TARGET_VALUE =
        UNRESOLVED

    P3_NUMERICAL_RISK_BUDGET_LIMIT =
        UNRESOLVED

## Scientific object

P3 controls simultaneous arithmetic full-ATR risk-budget demand.

For every canonical calibration exposure minute t, define:

    risk_budget_demand_t =
        simultaneous_full_atr_risk_fraction_t

For a candidate numerical P3 limit L, an exceedance occurs when:

    risk_budget_demand_t > L

Threshold equality is therefore not an exceedance.

The exact comparison rule is:

    EXCEEDANCE_COMPARISON =
        STRICTLY_GREATER_THAN

This convention must not change after calibration evidence is inspected.

## Canonical observation unit

The canonical observation unit is:

    ONE_CANONICAL_EXPOSURE_MINUTE

Only canonical exposure minutes containing at least one eligible open trade are
part of the primary calibration population.

No zero-exposure minutes may be inserted.

No exposure minute may be duplicated.

No exposure minute may be removed because its demand is inconvenient.

Each eligible exposure minute is evaluated exactly once.

## Calibration population

Let C be the complete frozen calibration exposure-minute population after all
prospectively authorized evidence, custody, eligibility, and support rules have
been applied.

For a candidate limit L:

    exceedance_count(L) =
        count(
            t in C
            where risk_budget_demand_t > L
        )

The denominator is:

    eligible_exposure_minute_count =
        count(C)

The canonical exceedance rate is:

    capacity_exceedance_rate(L) =
        Decimal(exceedance_count(L))
        /
        Decimal(eligible_exposure_minute_count)

## Zero denominator behavior

If:

    eligible_exposure_minute_count = 0

the calibration metric is invalid.

It must not be defined as zero.

It must not be imputed.

It must not silently pass.

The later calibration disposition contract must fail closed under this state.

Therefore:

    ZERO_ELIGIBLE_EXPOSURE_MINUTES =
        INVALID_CALIBRATION_EVIDENCE

## Supported-month boundary

Month-level support requirements are not selected by this contract.

The following remain:

    CALIBRATION_MINIMUM_SUPPORTED_MONTHS =
        UNRESOLVED

    CALIBRATION_MINIMUM_EVENT_SUPPORT =
        UNRESOLVED

A later support contract must define when a calendar month is supported and
whether unsupported months are excluded from the calibration population or
cause an insufficient-evidence disposition.

This contract does not silently resolve that decision.

## Calendar aggregation

The primary exceedance-rate statistic is computed over the canonical eligible
exposure-minute population.

It is not:

- an average of monthly exceedance rates;
- an average of yearly exceedance rates;
- strategy-weighted;
- trade-weighted;
- normalized by calendar minutes;
- normalized by total market minutes.

Any month-level or year-level exceedance summary is secondary unless separately
authorized.

## Trade multiplicity

An exposure minute remains one observation regardless of how many trades are
open during that minute.

Trade multiplicity affects:

    simultaneous_full_atr_risk_fraction_t

through the frozen arithmetic risk-budget construction.

It does not multiply the number of observations in the exceedance-rate
denominator.

## Strategy multiplicity

The number of active strategies does not alter observation weight.

Every canonical eligible exposure minute has equal primary calibration weight.

No strategy-specific weighting is authorized.

## Candidate limit semantics

The candidate P3 numerical limit L must be represented as Decimal.

It must be:

- finite;
- non-negative;
- deterministic;
- supplied under the later frozen calibration search/selection contract.

Binary floating-point values must not determine limit comparison or
exceedance-rate arithmetic.

## Numerical semantics

All scientifically material calculations must use Decimal.

The implementation must not use binary floating-point arithmetic to determine:

- simultaneous full-ATR risk demand;
- candidate P3 limit;
- threshold comparison;
- exceedance count conversion;
- exceedance rate;
- calibration target comparison.

Canonical Decimal serialization remains a later implementation contract.

## Missing or invalid demand

If any required canonical exposure minute has missing or non-finite
simultaneous full-ATR risk demand, the observation must not be silently
discarded.

Such evidence must fail closed under the later support/disposition contract.

Therefore:

    INVALID_RISK_BUDGET_DEMAND =
        FAIL_CLOSED

## Input-order invariance

For identical frozen calibration evidence and identical candidate limit L,
capacity exceedance evaluation must be:

- deterministic;
- independent of input trade ordering;
- independent of exposure-minute mapping insertion order;
- independent of filesystem traversal order;
- independent of strategy ordering;
- free from result-dependent filtering.

## No Generation-2C threshold reuse

Generation-2C p95, p99, maximum, or any other observed historical demand value
must not be inserted as L merely because it was observed.

Generation-2C remains design evidence only.

This metric contract defines how a candidate limit is evaluated.

It does not authorize how the candidate limit is selected.

## No performance optimization

Capacity exceedance rate must not be replaced by or optimized jointly against:

- portfolio return;
- realized profit;
- win rate;
- profit factor;
- maximum drawdown;
- strategy profitability;
- trade profitability;
- historical Generation-2C performance.

Admitted-trade retention remains a secondary diagnostic only.

## Current contract state

At this boundary:

    P3_THRESHOLD_CALIBRATION_METHOD =
        FIXED_EXCEEDANCE_RATE_TARGET

    P3_CALIBRATION_PRIMARY_METRIC =
        CAPACITY_EXCEEDANCE_RATE

    CALIBRATION_OBSERVATION_UNIT =
        ONE_CANONICAL_EXPOSURE_MINUTE

    EXCEEDANCE_COMPARISON =
        STRICTLY_GREATER_THAN

    ZERO_ELIGIBLE_EXPOSURE_MINUTES =
        INVALID_CALIBRATION_EVIDENCE

    INVALID_RISK_BUDGET_DEMAND =
        FAIL_CLOSED

    P3_CALIBRATION_TARGET_VALUE =
        UNRESOLVED

    P3_NUMERICAL_RISK_BUDGET_LIMIT =
        UNRESOLVED

    CALIBRATION_MINIMUM_SUPPORTED_MONTHS =
        UNRESOLVED

    CALIBRATION_MINIMUM_EVENT_SUPPORT =
        UNRESOLVED

    CALIBRATION_MONTH_COUNT =
        UNRESOLVED

    P3_CALIBRATION_EXECUTION =
        NOT_AUTHORIZED

    GENERATION_2D_EVALUATION =
        NOT_AUTHORIZED

No numerical exceedance-rate target is selected.

No numerical P3 limit is selected.

No calibration evidence is consumed.

No evaluation evidence is consumed.

No production execution is authorized.
