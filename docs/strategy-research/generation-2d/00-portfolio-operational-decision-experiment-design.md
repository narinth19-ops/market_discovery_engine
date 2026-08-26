# Generation-2D Portfolio Operational Decision Experiment Design

## Status

DESIGN BOUNDARY - PRE-EVALUATION SCIENTIFIC CONTRACT

Generation-2D is a new downstream experiment created because the completed
Generation-2C descriptive portfolio-feasibility experiment does not contain a
prospectively frozen operational acceptance rule.

Generation-2D does not modify Generation-2C.

It does not reinterpret the Generation-2C descriptive thresholds as operational
limits.

It does not authorize portfolio deployment.

It does not authorize production execution.

## Upstream evidence boundary

The immutable Generation-2C production artifact is:

    results/strategy_research/generation_2c/portfolio_feasibility_result.json

Its frozen file SHA-256 is:

    ff0ffc819df7ce67d6a8189e5251f1a25c0a88f9469205b694ceafc2ac771f91

Its frozen semantic result identity is:

    sha256:763af9716481da2ae5627008fb82fedefd005036edf4cbb2e971af2eca254ff3

Generation-2C is classified for Generation-2D as:

    DESIGN_EVIDENCE_ONLY

It is not independent evaluation evidence for Generation-2D.

The historical 2015-2026 population represented by Generation-2C is already
researcher-exposed.

It must not later be relabeled as:

- an untouched holdout;
- independent evaluation evidence;
- prospective validation evidence;
- independent confirmation evidence.

## Scientific motivation

Generation-2C established that the frozen nine-strategy family exhibits
non-trivial cross-strategy interaction, including concurrency, aggregate
position-multiplier stacking, arithmetic full-ATR risk-budget stacking,
overlap, concentration, and long-tailed exposure episodes.

Generation-2C did not establish whether any particular portfolio constraint,
capital policy, leverage rule, strategy exclusion, allocation rule, or
operational feasibility criterion should be adopted.

Generation-2D exists to define the scientific contract required before such an
operational decision can be evaluated.

## Primary scientific question

Generation-2D asks:

> Under a prospectively frozen portfolio accounting, capital-base, constraint,
> and evaluation-evidence contract, can one or more predeclared operational
> portfolio policies satisfy predeclared acceptance criteria without using the
> Generation-2C historical result as their validation evidence?

This question is intentionally downstream from Generation-2C.

## Evidence-role separation

Generation-2D must distinguish evidence roles before evaluation begins.

### Design evidence

Generation-2C may be used only to establish that portfolio interaction exists
and therefore that a portfolio-level coordination experiment is scientifically
necessary.

Generation-2C may inform the dimensions that a later experiment must measure,
including:

- concurrency;
- gross exposure demand;
- arithmetic full-ATR risk-budget stacking;
- temporal concentration;
- cross-strategy overlap;
- contiguous exposure episodes.

Generation-2C must not determine the passing value of any operational threshold.

### Evaluation evidence

The evidence used to accept or reject a Generation-2D operational policy must
be separately authorized before evaluation.

The exact evaluation-evidence source remains:

    UNRESOLVED

No already researcher-exposed historical population may be relabeled as
independent evaluation evidence.

If historical data are later used for engineering replay, calibration,
sensitivity analysis, or design comparison, those uses must be explicitly
classified and must not be confused with independent evaluation.

## Portfolio accounting boundary

Generation-2D requires a separately frozen portfolio accounting contract before
any portfolio-return, drawdown, or capital-adequacy metric may be evaluated.

The accounting contract must define at minimum:

- portfolio capital base;
- whether capital is fixed or evolves through time;
- aggregation convention;
- compounding convention;
- treatment of simultaneous positions;
- treatment of realized and unrealized PnL;
- treatment of transaction costs;
- treatment of financing;
- treatment of cross-strategy cash competition;
- treatment of collateral;
- treatment of netting;
- drawdown convention;
- treatment of missing or unavailable prices;
- deterministic timestamp and ownership semantics.

Existing strategy-level additive return conventions do not automatically become
portfolio-level accounting authority.

No portfolio PnL may be constructed until this contract is frozen.

## Capital-base boundary

Generation-2D must explicitly define the denominator against which portfolio
risk, exposure, return, drawdown, and capital consumption are measured.

The capital-base rule must be fixed before evaluation evidence is inspected.

The design must not infer required capital retrospectively from the maximum,
p95, p99, or any other observed Generation-2C statistic.

The capital-base decision is therefore currently:

    UNRESOLVED

## Admissible operational-policy classes

Generation-2D may later evaluate only policy classes that are explicitly frozen
before evaluation.

Candidate policy classes may include, subject to separate scientific approval:

- family-level concurrency control;
- aggregate exposure control;
- aggregate arithmetic risk-budget control;
- portfolio capital-reservation rules;
- deterministic admission rules for simultaneously eligible trades;
- deterministic cross-strategy coordination rules.

This document does not select any such policy.

The following remain unauthorized at this design boundary:

- a numerical active-strategy cap;
- a numerical active-trade cap;
- a summed-position-multiplier cap;
- a simultaneous full-ATR risk cap;
- a leverage cap;
- portfolio weights;
- strategy exclusions;
- pairwise-overlap rejection thresholds;
- capital-allocation percentages;
- episode-duration rejection thresholds.

## Strategy-family preservation

The frozen nine-strategy family remains the scientific population inherited
from Generation-2C.

Generation-2D must not silently redefine the family.

Any experiment that studies removal, replacement, ranking, weighting, or
subset selection of strategies must identify that operation explicitly as a
new intervention and must not present it as the unchanged nine-strategy family.

## Decision surface

Generation-2D requires a prospective decision surface that maps predeclared
metrics to predeclared dispositions.

The exact numerical acceptance and rejection criteria are not selected in this
document.

They remain:

    UNRESOLVED

A future contract must specify, before evaluation evidence is inspected:

1. the operational policy or policies under evaluation;
2. the accounting and capital-base model;
3. primary metrics;
4. secondary diagnostics;
5. acceptance criteria;
6. rejection criteria;
7. insufficient-evidence criteria where applicable;
8. treatment of missing or invalid observations;
9. evaluation horizon;
10. stopping rule;
11. multiplicity treatment if multiple policies or criteria are tested;
12. deterministic tie-breaking and ordering semantics.

## Permitted disposition architecture

A later Generation-2D evaluation may use a disposition architecture such as:

    ACCEPTED
    REJECTED
    INSUFFICIENT_EVIDENCE
    INVALID

The exact vocabulary and semantics must be frozen before execution.

This document does not assign any current disposition to the nine-strategy
portfolio.

## Anti-retrospective-selection rule

Observed Generation-2C results must not be used to select a threshold and then
validate that threshold against the same evidence.

Generation-2D therefore prohibits using Generation-2C values to retrospectively
choose:

- maximum active strategy count;
- maximum active trade count;
- maximum summed position multiplier;
- maximum simultaneous full-ATR risk fraction;
- maximum episode duration;
- strategy-removal thresholds;
- overlap thresholds;
- leverage;
- capital allocation;
- portfolio weights;
- required capital.

Generation-2C may motivate which dimensions require control.

It may not determine the passing values of those controls.

## Calibration and evaluation separation

If Generation-2D later requires calibration of a policy parameter, calibration
evidence and evaluation evidence must be explicitly separated.

The same evidence must not be used both to choose the parameter and to claim
independent validation of that chosen parameter.

Possible future architectures include:

- externally justified fixed parameters;
- design/calibration/evaluation splits established before inspection;
- future unseen evaluation data;
- deterministic simulation or analytical calibration where scientifically
  appropriate.

No architecture is selected by this document.

## Broker and execution boundary

Generation-2D does not automatically establish broker executability.

Any claim involving real deployable capital must separately define, where
material:

- contract size;
- lot constraints;
- broker margin;
- maintenance margin;
- liquidation or stop-out rules;
- financing;
- spreads;
- commissions;
- slippage;
- liquidity;
- fill mechanics;
- execution latency;
- order interaction.

Absent such authority, conclusions must remain portfolio-policy or accounting
conclusions rather than broker-feasibility claims.

## Required identities and provenance

Before Generation-2D execution, later contracts must define identities for the
scientifically material objects, including as applicable:

- design contract;
- accounting contract;
- capital-base contract;
- operational-policy specification;
- evaluation-evidence manifest;
- evaluation run;
- evaluation result;
- disposition result;
- publication artifact.

All upstream Generation-2C artifacts remain read-only.

## Current unresolved scientific decisions

The following are deliberately unresolved at this boundary:

    EVALUATION_EVIDENCE_SOURCE = UNRESOLVED

    PORTFOLIO_ACCOUNTING_MODEL = UNRESOLVED

    PORTFOLIO_CAPITAL_BASE = UNRESOLVED

    ADMISSIBLE_POLICY_SET = UNRESOLVED

    PRIMARY_DECISION_METRICS = UNRESOLVED

    ACCEPTANCE_CRITERIA = UNRESOLVED

    REJECTION_CRITERIA = UNRESOLVED

    EVALUATION_HORIZON = UNRESOLVED

    STOPPING_RULE = UNRESOLVED

    BROKER_EXECUTION_MODEL = UNRESOLVED

These unresolved values are scientific design gates.

They are not implementation defects.

## Current scientific disposition

At this boundary:

    GENERATION_2C_ROLE = DESIGN_EVIDENCE_ONLY

    GENERATION_2C_AS_EVALUATION_EVIDENCE = PROHIBITED

    RESEARCHER_EXPOSED_2015_2026_AS_UNTOUCHED_HOLDOUT = PROHIBITED

    GENERATION_2D_DESIGN = OPEN

    PORTFOLIO_OPERATIONAL_POLICY = NOT_SELECTED

    PORTFOLIO_ACCOUNTING_MODEL = UNRESOLVED

    PORTFOLIO_CAPITAL_BASE = UNRESOLVED

    NUMERICAL_OPERATIONAL_THRESHOLDS = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No trading recommendation is produced.

No strategy is removed.

No portfolio weight is selected.

No leverage is selected.

No capital requirement is claimed.

No historical artifact is mutated.

No production execution is authorized.
