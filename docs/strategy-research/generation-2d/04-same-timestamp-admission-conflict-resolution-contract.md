# Generation-2D Same-Timestamp Admission Conflict-Resolution Contract

## Status

DESIGN CONTRACT - PRE-THRESHOLD ADMISSION SEMANTICS

This contract freezes deterministic same-timestamp admission semantics for the
Generation-2D primary P3 policy class.

It does not select the numerical P3 risk-budget limit.

It does not define Generation-2D acceptance criteria.

It does not authorize evaluation evidence.

It does not authorize Generation-2D execution.

## Governing policy authority

The primary policy class is:

    P3_HARD_AGGREGATE_ARITHMETIC_RISK_BUDGET_CONSTRAINT

The numerical risk-budget limit remains:

    P3_NUMERICAL_RISK_BUDGET_LIMIT = UNRESOLVED

This contract resolves only admission ordering and conflict semantics.

## Scientific problem

More than one frozen eligible trade may share the same canonical entry
timestamp.

If admitting all same-timestamp trades would exceed the later frozen P3
capacity limit, an implementation must not obtain different results from:

- source row ordering;
- strategy iteration order;
- dictionary insertion order;
- filesystem traversal order;
- unstable sorting;
- implementation-specific object ordering.

Therefore same-timestamp admission must be deterministic and prospectively
frozen before any numerical P3 threshold is evaluated.

## Atomic timestamp decision boundary

All trades sharing one canonical entry timestamp form one:

    SAME_TIMESTAMP_ELIGIBILITY_BATCH

The portfolio state immediately before that timestamp is evaluated once.

No trade in the batch may obtain priority merely because it was encountered
first by the implementation.

## Primary conflict-resolution rule

The primary Generation-2D P3 policy uses:

    SAME_TIMESTAMP_ADMISSION_RULE =
        ALL_OR_NONE_BATCH_ADMISSION

For a same-timestamp eligibility batch, compute the aggregate incremental
arithmetic full-ATR risk-budget demand of all trades in the batch.

If the complete batch remains within the later frozen P3 capacity limit, all
trades in the batch are admitted.

If the complete batch would exceed the later frozen P3 capacity limit, no trade
in that batch is admitted.

The primary rule must not select a subset of the simultaneous batch.

## Scientific rationale

All-or-none batch admission avoids introducing an otherwise arbitrary ranking
among trades that become eligible at the same canonical timestamp.

It preserves timestamp symmetry and prevents strategy identity, input order,
trade size, historical performance, or implementation order from becoming an
unstated admission priority.

This rule introduces no post-result optimization.

## No within-batch ranking

The following are prohibited in the primary P3 policy:

    STRATEGY_PRIORITY = PROHIBITED

    INPUT_ORDER_PRIORITY = PROHIBITED

    SMALLEST_TRADE_FIRST = PROHIBITED

    LARGEST_TRADE_FIRST = PROHIBITED

    HISTORICAL_PERFORMANCE_PRIORITY = PROHIBITED

    RANDOM_PRIORITY = PROHIBITED

    OPTIMIZED_SUBSET_SELECTION = PROHIBITED

No knapsack, greedy packing, subset maximization, or capacity-utilization
optimization may be applied to a same-timestamp batch.

## Partial admission

Primary P3 same-timestamp handling prohibits partial batch admission.

Therefore:

    PARTIAL_BATCH_ADMISSION = PROHIBITED

If later research wishes to evaluate deterministic subset admission, that is a
new policy intervention requiring separate scientific authority.

## Partial position scaling

Frozen trade size remains unchanged.

Therefore:

    PARTIAL_POSITION_SCALING = PROHIBITED

A batch must not be made admissible by reducing one or more position
multipliers.

## Trade deferral

Rejected same-timestamp trades must not be postponed to a later timestamp.

Therefore:

    TRADE_DEFERRAL = PROHIBITED_IN_PRIMARY_POLICY

Deferral would alter the frozen entry semantics.

## Capacity-state semantics

The P3 capacity test for a same-timestamp batch must use portfolio state
immediately before the canonical entry timestamp.

Trades exiting at exactly the same canonical timestamp require an explicit
event-order convention.

The primary event ordering is:

    EXIT_REALIZATION_AND_CAPACITY_RELEASE_BEFORE_ENTRY_ADMISSION

Therefore, at timestamp t:

1. canonical exits at t are processed;
2. capacity associated with those exited trades is released;
3. the portfolio pre-entry state for t is established;
4. all eligible entries at t form one same-timestamp batch;
5. the complete batch is tested atomically against the P3 capacity limit.

This event ordering is deterministic and applies to all strategies equally.

## No outcome look-ahead

Admission at timestamp t may use only information authorized as available at or
before t.

It must not use:

- future exit outcomes;
- future realized return;
- future holding duration;
- future maximum adverse excursion;
- future strategy performance;
- future portfolio state.

The admission decision must remain prospective with respect to trade outcomes.

## Capacity quantity

The admission quantity is the frozen arithmetic full-ATR risk-budget demand
associated with each eligible trade under the inherited sizing semantics.

This quantity remains a descriptive/accounting risk-budget proxy.

It is not:

- broker margin;
- required cash;
- expected loss;
- VaR;
- realized loss;
- liquidation risk.

## Determinism requirements

For identical frozen eligible trades, identical preceding portfolio state, and
identical later-frozen P3 numerical threshold, admission results must be:

- deterministic;
- invariant to source row order;
- invariant to mapping insertion order;
- invariant to filesystem traversal order;
- invariant to same-timestamp input permutation;
- independent of strategy naming order.

## Failure behavior

The admission evaluator must fail closed if a same-timestamp batch contains a
trade with scientifically required invalid or missing admission inputs.

The implementation must not silently remove the invalid member and evaluate the
remaining subset.

The later evaluation contract must define the resulting disposition.

## Threshold separation

This contract does not select a numerical P3 threshold.

Therefore:

    P3_NUMERICAL_RISK_BUDGET_LIMIT = UNRESOLVED

    NUMERICAL_OPERATIONAL_THRESHOLDS = NOT_AUTHORIZED

Generation-2C observed p95, p99, maximum, yearly, episode, or concentration
values must not be used by this contract to determine that limit.

## Evaluation separation

This contract does not authorize evaluation evidence.

Therefore:

    EVALUATION_EVIDENCE_SOURCE = UNRESOLVED

    ACCEPTANCE_CRITERIA = UNRESOLVED

    REJECTION_CRITERIA = UNRESOLVED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

## Current disposition

At this contract boundary:

    PRIMARY_OPERATIONAL_POLICY_CLASS =
        P3_HARD_AGGREGATE_ARITHMETIC_RISK_BUDGET_CONSTRAINT

    SAME_TIMESTAMP_ADMISSION_RULE =
        ALL_OR_NONE_BATCH_ADMISSION

    SAME_TIMESTAMP_BATCH_ATOMICITY =
        REQUIRED

    EXIT_ENTRY_EVENT_ORDER =
        EXIT_REALIZATION_AND_CAPACITY_RELEASE_BEFORE_ENTRY_ADMISSION

    PARTIAL_BATCH_ADMISSION =
        PROHIBITED

    PARTIAL_POSITION_SCALING =
        PROHIBITED

    TRADE_DEFERRAL =
        PROHIBITED_IN_PRIMARY_POLICY

    STRATEGY_PRIORITY =
        PROHIBITED

    INPUT_ORDER_PRIORITY =
        PROHIBITED

    OPTIMIZED_SUBSET_SELECTION =
        PROHIBITED

    P3_NUMERICAL_RISK_BUDGET_LIMIT =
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

No strategy priority is introduced.

No trade-size modification is authorized.

No evaluation evidence is authorized.

No production execution is authorized.
