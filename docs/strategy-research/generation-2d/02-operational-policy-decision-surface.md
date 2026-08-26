# Generation-2D Operational Policy Decision Surface

## Status

DESIGN DECISION SURFACE - PRE-POLICY-SELECTION

This document defines the unresolved operational-policy decision surface for
Generation-2D.

It is subordinate to:

    00-portfolio-operational-decision-experiment-design.md
    01-portfolio-accounting-and-capital-base-contract.md

It does not authorize Generation-2D evaluation.

It does not select a numerical operational threshold.

It does not select a strategy subset, portfolio weight, leverage value, or
broker-capital requirement.

## Frozen accounting dependency

Generation-2D primary accounting is already frozen as:

    PORTFOLIO_ACCOUNTING_MODEL =
        FIXED_NORMALIZED_REALIZED_ADDITIVE_GROSS_ONLY

    PORTFOLIO_CAPITAL_BASE =
        FIXED_EXOGENOUS_NORMALIZED_CAPITAL

    NORMALIZED_INITIAL_CAPITAL =
        Decimal("1")

    CAPITAL_BASE_EVOLUTION =
        FIXED

    COMPOUNDING_MODEL =
        NONE

    CROSS_STRATEGY_NETTING =
        PROHIBITED

The remaining policy question is therefore not how portfolio accounting works.

The remaining question is what deterministic operational intervention, if any,
is permitted when simultaneous eligible trades create portfolio demand that
exceeds a prospectively authorized constraint.

## Scientific policy question

Generation-2D must decide:

> When multiple frozen eligible trades compete for limited portfolio capacity,
> what prospectively frozen intervention class may determine admission without
> silently changing the scientific strategy family or introducing
> result-dependent optimization?

## Policy intervention boundary

A Generation-2D operational policy may act only on admission or capacity
handling.

It must not alter:

- strategy predicates;
- signal timestamps;
- entry timestamps;
- exit rules;
- target risk fraction;
- frozen position multipliers;
- realized trade outcomes;
- Generation-2C historical artifacts.

The policy may determine whether an otherwise eligible trade is admitted under
portfolio-level constraints only after that intervention is prospectively
frozen.

## Candidate policy classes

The admissible scientific decision surface contains the following candidate
classes.

### P0 - No portfolio admission constraint

All frozen eligible trades are admitted.

This preserves the underlying family without operational coordination.

It is a valid comparator but does not resolve capital competition.

### P1 - Hard family-level concurrency constraint

Admission is permitted only while a frozen family-level concurrent-trade or
concurrent-strategy limit is not exceeded.

The numerical limit is not selected here.

### P2 - Hard aggregate exposure constraint

Admission is permitted only while a frozen aggregate
summed-position-multiplier limit is not exceeded.

The numerical limit is not selected here.

### P3 - Hard aggregate arithmetic risk-budget constraint

Admission is permitted only while a frozen simultaneous full-ATR risk-budget
limit is not exceeded.

The numerical limit is not selected here.

### P4 - Composite deterministic constraint

Admission requires simultaneous satisfaction of more than one prospectively
frozen capacity condition.

The component limits and Boolean combination are not selected here.

## Admission conflict surface

Any capacity-constrained policy requires a deterministic rule for cases where
multiple trades become eligible at the same canonical timestamp.

The following conflict-resolution approaches are scientifically distinct and
must not be mixed implicitly:

- admit all if jointly feasible;
- deterministic strategy-independent tie-break;
- deterministic canonical identity ordering;
- reject all conflicting simultaneous admissions;
- another prospectively justified deterministic rule.

The following are not authorized without separate intervention authority:

- strategy ranking;
- historical profitability priority;
- Sharpe priority;
- Generation-2C overlap priority;
- random selection;
- adaptive optimization;
- proportional resizing;
- partial position scaling;
- retrospective best-subset selection.

## No hidden first-come authority

Input row order, filesystem order, mapping insertion order, or incidental
serialization order must not create admission priority.

If a future policy uses ordering, the ordering key must be scientifically
material, explicit, deterministic, and identity-bound before evaluation.

## Strategy-family interpretation

A policy that rejects an otherwise eligible trade changes realized portfolio
participation but does not redefine the underlying frozen nine-strategy family.

Therefore later results must distinguish:

    SCIENTIFIC_STRATEGY_FAMILY

from:

    POLICY_ADMITTED_TRADE_POPULATION

A constrained policy must not claim that rejected trades or strategies ceased
to belong to the scientific family.

## Scaling prohibition

Primary Generation-2D policy evaluation must not silently scale frozen position
multipliers.

Therefore:

    PARTIAL_POSITION_SCALING = PROHIBITED

An admitted trade retains its exact frozen position multiplier.

A rejected trade contributes no realized PnL under that policy evaluation.

Any fractional-resizing experiment is a separate intervention requiring new
authority.

## Deferral boundary

Trade deferral changes execution timing and therefore changes the frozen trade
semantics.

Accordingly:

    TRADE_DEFERRAL = PROHIBITED_IN_PRIMARY_POLICY_SURFACE

Primary policy decisions are admission or rejection at the original frozen
eligibility timestamp only.

## Numerical-threshold boundary

This document does not authorize numerical values for:

- concurrent active trades;
- concurrent active strategies;
- summed position multiplier;
- simultaneous full-ATR risk fraction;
- leverage;
- capital allocation;
- overlap;
- episode duration.

Generation-2C p95, p99, maxima, or other observed historical values must not be
converted directly into Generation-2D acceptance thresholds.

## Policy comparison boundary

If multiple candidate policy classes are later evaluated, the policy family,
parameter grid, comparison metric, multiplicity treatment, and selection rule
must be frozen before evaluation evidence is inspected.

Generation-2D must not:

- try many caps and report the best;
- select a policy because historical Generation-2C performance improves;
- discard policies after observing unfavorable outcomes;
- optimize a threshold on the evaluation population.

## Required next scientific decisions

Before implementation, Generation-2D must separately freeze:

1. primary operational-policy class;
2. whether an unconstrained comparator is mandatory;
3. exact capacity metric;
4. exact numerical threshold source;
5. simultaneous-admission conflict rule;
6. policy-invalidity conditions;
7. primary decision metrics;
8. acceptance and rejection criteria;
9. calibration/evaluation evidence separation;
10. evaluation horizon and stopping rule.

## Current policy disposition

At this boundary:

    GENERATION_2D_OPERATIONAL_POLICY =
        NOT_SELECTED

    ADMISSIBLE_POLICY_CLASSES =
        P0_P1_P2_P3_P4_DECISION_SURFACE

    CAPITAL_COMPETITION_POLICY =
        UNRESOLVED

    PARTIAL_POSITION_SCALING =
        PROHIBITED

    TRADE_DEFERRAL =
        PROHIBITED_IN_PRIMARY_POLICY_SURFACE

    STRATEGY_PRIORITY =
        PROHIBITED_UNLESS_SEPARATELY_AUTHORIZED

    INPUT_ORDER_PRIORITY =
        PROHIBITED

    NUMERICAL_OPERATIONAL_THRESHOLDS =
        NOT_AUTHORIZED

    PRIMARY_DECISION_METRICS =
        UNRESOLVED

    ACCEPTANCE_CRITERIA =
        UNRESOLVED

    EVALUATION_EVIDENCE_SOURCE =
        UNRESOLVED

    GENERATION_2D_EVALUATION =
        NOT_AUTHORIZED

No strategy is removed from the scientific family.

No portfolio weight is selected.

No leverage is selected.

No numerical capacity threshold is selected.

No production execution is authorized.
