# Generation-2D Operational Policy Class Adjudication

## Status

SCIENTIFIC ADJUDICATION - POLICY CLASS ONLY

This record freezes the Generation-2D operational-policy class architecture.

It does not select any numerical operational threshold.

It does not define acceptance or rejection criteria.

It does not authorize evaluation evidence.

It does not authorize Generation-2D execution.

## Governing boundaries

This adjudication is subordinate to:

- 00-portfolio-operational-decision-experiment-design.md
- 01-portfolio-accounting-and-capital-base-contract.md
- 02-operational-policy-decision-surface.md

Generation-2C remains design evidence only.

Observed Generation-2C values must not be used to select any numerical
Generation-2D policy threshold.

## Adjudicated policy architecture

The frozen policy-class architecture is:

    P0 = MANDATORY_UNCONSTRAINED_COMPARATOR

    P1 = SECONDARY_STRUCTURAL_COMPARATOR

    P2 = SECONDARY_EXPOSURE_POLICY_CANDIDATE

    P3 = PRIMARY_OPERATIONAL_POLICY_CLASS

    P4 = DEFERRED

## Primary policy class

The primary Generation-2D operational policy class is:

    P3 - HARD_AGGREGATE_ARITHMETIC_RISK_BUDGET_CONSTRAINT

P3 admits a trade only when admission would remain within a prospectively
frozen simultaneous full-ATR arithmetic risk-budget limit.

The numerical limit is not selected by this adjudication.

## Scientific rationale

P3 is selected as the primary policy class because it is the closest
portfolio-capacity intervention to the already frozen Generation-2B sizing
estimand.

The frozen upstream relationship is:

    position_multiplier_i =
        target_risk_fraction / atr_fraction_i

and the corresponding normalized full-ATR risk representation preserves the
frozen target-risk semantics.

Generation-2C subsequently characterized simultaneous arithmetic full-ATR
risk-budget stacking across the frozen nine-strategy family.

P3 therefore introduces fewer new semantic assumptions than a constraint based
only on trade count, strategy count, or raw position multiplier.

This rationale does not use observed Generation-2C values to choose a passing
threshold.

## Interpretation boundary

The P3 capacity quantity remains:

    ARITHMETIC_FULL_ATR_RISK_BUDGET_PROXY

It must not be interpreted as:

- portfolio VaR;
- expected loss;
- realized loss;
- mark-to-market drawdown;
- broker margin;
- required cash capital;
- liquidation risk;
- safe leverage.

Those claims require separate authority.

## Mandatory comparator

P0 remains mandatory as the unconstrained comparator.

P0 admits all frozen eligible trades and provides the reference accounting path
against which later authorized policy interventions may be compared.

P0 is not interpreted as operationally acceptable merely because it is the
unconstrained comparator.

## Secondary comparators

P1 remains a secondary structural comparator.

Its scientific role is to evaluate whether a simple count-based capacity
constraint behaves materially differently from a risk-budget-based policy.

P2 remains a secondary exposure-policy candidate.

Its scientific role is to distinguish control of summed position-multiplier
demand from control of arithmetic full-ATR risk-budget demand.

Neither P1 nor P2 is selected as the primary Generation-2D policy.

## Deferred composite policy

P4 is deferred.

A composite policy would introduce multiple simultaneous capacity dimensions,
Boolean combination semantics, additional threshold choices, and additional
multiplicity or tuning concerns.

Generation-2D must not introduce P4 into the primary evaluation unless a later
scientific contract explicitly reopens and authorizes the composite-policy
decision.

## Strategy-family preservation

All policy classes operate on the same frozen nine-strategy scientific family.

This adjudication does not authorize:

- strategy removal;
- strategy replacement;
- strategy weighting;
- strategy ranking;
- subset selection.

A rejected trade under a later capacity policy is a policy intervention outcome
and must not be reinterpreted as removal of the underlying strategy from the
scientific family.

## Partial scaling prohibition

Primary Generation-2D policy evaluation must preserve frozen trade size.

Therefore:

    PARTIAL_POSITION_SCALING = PROHIBITED

A policy may later admit or reject a trade according to a separately frozen
admission contract.

It must not resize the trade to fit remaining capacity.

## Deferral prohibition

Primary policy evaluation must not delay an eligible trade to a later timestamp.

Therefore:

    TRADE_DEFERRAL = PROHIBITED_IN_PRIMARY_POLICY

A delayed trade would alter the frozen entry semantics and create a new trading
intervention.

## Conflict-resolution gate

P3 cannot be executed until simultaneous-admission conflict resolution is
prospectively frozen.

The following remain unresolved:

    SAME_TIMESTAMP_ADMISSION_RULE = UNRESOLVED

    TIE_BREAKING_RULE = UNRESOLVED

No strategy-priority or input-order priority is authorized.

## Numerical threshold gate

This adjudication freezes the policy dimension only.

Therefore:

    P3_NUMERICAL_RISK_BUDGET_LIMIT = UNRESOLVED

    NUMERICAL_OPERATIONAL_THRESHOLDS = NOT_AUTHORIZED

The threshold must not be derived retrospectively from Generation-2C maximum,
p95, p99, episode, yearly, strategy-contribution, or pairwise-overlap results.

## Decision-metric gate

The primary policy class is now frozen, but the metrics used to accept or
reject the policy remain unresolved.

Therefore:

    PRIMARY_DECISION_METRICS = UNRESOLVED

    ACCEPTANCE_CRITERIA = UNRESOLVED

    REJECTION_CRITERIA = UNRESOLVED

    INSUFFICIENT_EVIDENCE_CRITERIA = UNRESOLVED

## Evaluation-evidence gate

This adjudication does not authorize any evaluation dataset.

Therefore:

    EVALUATION_EVIDENCE_SOURCE = UNRESOLVED

    EVALUATION_HORIZON = UNRESOLVED

    STOPPING_RULE = UNRESOLVED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

Researcher-exposed 2015-2026 evidence must not be relabeled as independent
Generation-2D evaluation evidence.

## Current disposition

At this boundary:

    PRIMARY_OPERATIONAL_POLICY_CLASS =
        P3_HARD_AGGREGATE_ARITHMETIC_RISK_BUDGET_CONSTRAINT

    P0_ROLE =
        MANDATORY_UNCONSTRAINED_COMPARATOR

    P1_ROLE =
        SECONDARY_STRUCTURAL_COMPARATOR

    P2_ROLE =
        SECONDARY_EXPOSURE_POLICY_CANDIDATE

    P4_ROLE =
        DEFERRED

    PARTIAL_POSITION_SCALING =
        PROHIBITED

    TRADE_DEFERRAL =
        PROHIBITED_IN_PRIMARY_POLICY

    P3_NUMERICAL_RISK_BUDGET_LIMIT =
        UNRESOLVED

    SAME_TIMESTAMP_ADMISSION_RULE =
        UNRESOLVED

    NUMERICAL_OPERATIONAL_THRESHOLDS =
        NOT_AUTHORIZED

    ACCEPTANCE_CRITERIA =
        UNRESOLVED

    EVALUATION_EVIDENCE_SOURCE =
        UNRESOLVED

    GENERATION_2D_EVALUATION =
        NOT_AUTHORIZED

No numerical threshold is selected.

No acceptance criterion is selected.

No evaluation evidence is authorized.

No strategy is removed.

No portfolio weight is selected.

No leverage is selected.

No broker-capital claim is made.

No production execution is authorized.
