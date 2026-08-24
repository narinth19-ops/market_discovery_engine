# Phase 2 fixed-hypothesis validation design

## Question

Does each of the nine fixed, executable hypotheses retain historical evidence
after the preregistered timing, overlap, fill, cost, and accounting rules are
applied?

Phase 2 is selection-aware historical strategy research, not independent
confirmation.

## Required freeze before execution

- immutable identities for the nine hypothesis records and common contracts;
- exact historical feature implementation and prior-state replay;
- canonical one-minute bar/timezone/missing-bar policy;
- deterministic fill and gap-through-barrier rules;
- gross-return denominator and instrument point-value conversion;
- cost source or outcome-independent sensitivity grid;
- chronological folds/subperiods and reporting schema;
- code, input, configuration, and run identities.

## Evaluation requirements

1. Replay chronologically; never fit regime boundaries on evaluation years.
2. Enforce one active trade per hypothesis and report ignored events.
3. Purge or use dependence-aware inference where overlapping 10-bar outcomes
   affect uncertainty; apply embargo only when justified and frozen.
4. Report yearly and meaningful subperiod results, event/trade counts, barrier
   and timeout exits, gross/net returns, turnover, exposure, drawdown, and
   concentration.
5. Report regime stability without choosing regimes by observed profitability.
6. Report simultaneous events, nested-predicate overlap, and likely exposure
   correlation across hypotheses without constructing a portfolio.
7. Keep all nine results visible and explicitly account for selection from 374
   raw candidates through 90 patterns and 34 clusters.

## Sensitivity and perturbation

Allowed sensitivity dimensions must be externally justified and frozen before
results. They may test data/fill/cost uncertainty but may not search holding
period, entry delay, direction, barriers, leverage, or edge combinations. Any
post-result change creates a new exploratory contract and cannot replace the
V1 result.

## Acceptance outputs

Phase 2 must produce immutable event, trade, exclusion, overlap, cost, and
metric artifacts with complete lineage. Its gate may classify hypotheses for
further research, but cannot upgrade them to prospective confirmation.
