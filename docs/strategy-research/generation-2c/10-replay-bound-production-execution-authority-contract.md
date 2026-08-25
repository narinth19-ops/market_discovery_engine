# Generation-2C Replay-Bound Production Execution Authority Contract

Status: `FROZEN — EXECUTION IMPLEMENTATION NOT YET AUTHORIZED`

## Authority boundary

This contract freezes the corrected Generation-2C production execution
boundary after closure of the sized-trade input blocker.

It is subordinate to the frozen Generation-2C contracts:

    00-portfolio-feasibility-design.md
    01-distribution-summary-contract.md
    02-concentration-diagnostics-contract.md
    03-contiguous-exposure-episode-contract.md
    04-canonical-result-contract.md
    05-execution-runner-contract.md
    06-publication-artifact-contract.md
    07-production-invocation-authority-contract.md
    08-blocked-production-input-authority.md
    09-sized-trade-replay-ingress-authority-contract.md

and to the complete frozen Generation-2B trade-level sizing replay authority
chain.

This contract does not execute Generation-2C.

It authorizes only the next RED/GREEN implementation milestone required to
bind production invocation to the verified sized-trade replay ingress.

## Current implementation checkpoint

The exact repository checkpoint from which this authority is frozen is:

    git_commit =
        15488836495e42779ab143523989926718c22d8b

At this checkpoint:

- the sized-trade replay ingress implementation exists;
- its focused tests pass;
- the complete Generation-2C regression passes;
- the Generation-2C production artifact does not exist;
- production invocation still accepts caller-supplied `trades`.

This final condition is not authorized for production execution.

## Frozen replay authority

The only authorized Generation-2C trade input source is:

    results/strategy_research/generation_2b/
        trade_level_sizing_replay.json

Exact file SHA-256:

    863ebbe8cf601bcca232075cd278f8888dfe38c748529fe7382ba959ca68f523

Exact artifact identity:

    sha256:863ebbe8cf601bcca232075cd278f8888dfe38c748529fe7382ba959ca68f523

Exact semantic replay identity:

    sha256:8850434c5a2d6aa21f91e53b60181c02527566cdd1b75b49ccf69b052171a182

Exact replay authority identity:

    sha256:0da17b25695ea103e578d2678762297df9bc34a4c082ad7155490008da61ac6f

Exact trade count:

    584914

No alternate replay artifact or caller-created trade collection is
authorized.

## Frozen historical Generation-2B authority

The replay remains subordinate to:

    results/strategy_research/generation_2b/
        corrected_execution_result.json

Exact file SHA-256:

    2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

Exact semantic identity:

    sha256:4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393

These authorities must remain unchanged.

## Frozen strategy family

The exact strategy family and order remain:

    STRAT_G1_0001_V1
    STRAT_G1_0013_V1
    STRAT_G1_0002_V1
    STRAT_G1_0016_V1
    STRAT_G1_0019_V1
    STRAT_G1_0024_V1
    STRAT_G1_0027_V1
    STRAT_G1_0023_V1
    STRAT_G1_0022_V1

No strategy may be added, removed, reordered, filtered, ranked, or replaced.

## Required production input binding

Generation-2C production invocation must no longer obtain authoritative
`ExposureTrade` values from a caller-supplied `trades=` argument.

The authorized logical path is exactly:

    frozen Generation-2B trade-level sizing replay
        ->
    ingest_generation2c_sized_trade_replay
        ->
    Generation2CSizedTradeReplayIngressResult
        ->
    exact ordered tuple[ExposureTrade, ...]
        ->
    run_generation2c_portfolio_feasibility
        ->
    canonical Generation-2C result
        ->
    publish_generation2c_portfolio_feasibility_result

The ingress result is the sole authority for the production trade tuple.

## Caller-supplied trade prohibition

Production invocation must not permit a caller to substitute, inject,
construct, filter, reorder, or otherwise supply the authoritative trade
collection.

In particular, the production invocation public surface must not accept:

    trades: tuple[ExposureTrade, ...]
    trades: tuple[ExposureTrade, ...] | None

or any semantically equivalent caller-controlled trade payload.

Removing caller-supplied trade authority is an execution-integrity correction,
not a change to Generation-2C scientific semantics.

## Ingress verification requirement

Before the Generation-2C runner is called, production invocation must obtain
the ingress result through the frozen ingress boundary.

The ingress boundary is responsible for verification of:

- replay artifact path;
- replay artifact SHA-256;
- replay semantic identity;
- replay authority identity;
- historical Generation-2B authority;
- target risk;
- strategy family and order;
- ledger identities;
- trade count;
- replay trade structure;
- row provenance;
- deterministic representation translation.

Production invocation must not duplicate scientific reconstruction or
Generation-2B sizing computation.

## Verify-before-evaluate

The runner must not execute unless all required authorities have passed.

The required ordering is:

1. requested scientific authority verification;
2. repository/code authority verification;
3. frozen historical Generation-2B authority verification where required by
   the existing invocation contract;
4. sized-trade replay ingress authority verification and materialization;
5. ingress-result authority verification;
6. Generation-2C runner execution;
7. canonical publication verification and publication.

Any failure before step 6 must result in zero Generation-2C scientific
evaluation.

## Ingress-result binding

Before passing trades to the runner, invocation must verify at minimum:

    ingress_result.replay_semantic_identity
        ==
    sha256:8850434c5a2d6aa21f91e53b60181c02527566cdd1b75b49ccf69b052171a182

    ingress_result.replay_artifact_identity
        ==
    sha256:863ebbe8cf601bcca232075cd278f8888dfe38c748529fe7382ba959ca68f523

    ingress_result.trade_count == 584914

    len(ingress_result.trades) == 584914

The exact tuple returned by ingress must be passed to the frozen runner.

Invocation must not copy with altered semantics, sort, filter, deduplicate,
regroup, truncate, extend, or recompute the ingress trade collection.

## No Generation-2B sizing recomputation

The corrected production path must not invoke Generation-2B sizing
recomputation.

It must consume the frozen replay through the ingress boundary only.

No call is authorized to:

    evaluate_generation2b_sizing_trade
    replay_generation2b_trade_level_sizing

or any equivalent sizing reconstruction path.

## Existing Generation-2C scientific authority remains frozen

This binding correction does not authorize changes to:

- evaluator mathematics;
- target risk;
- strategy family;
- distribution-summary definitions;
- concentration diagnostics;
- exposure episode semantics;
- pairwise overlap semantics;
- canonical result schema;
- semantic result identity algorithm;
- runner scientific behavior;
- publication serialization;
- publication destination.

Only production input provenance and invocation binding are reopened.

## Relationship to contract 07

`07-production-invocation-authority-contract.md` remains historical authority
for the original Generation-2C invocation design.

Its scientific restrictions remain in force.

However, its generic allowance for:

    frozen Generation-2C ExposureTrade inputs

is now narrowed by contracts 09 and 10.

For production execution, those inputs must originate exclusively from the
verified sized-trade replay ingress.

Caller-supplied `trades` are no longer sufficient authority.

Historical contract 07 must not be rewritten.

## Repository authority transition

The code commit recorded in contract 07 predates the sized-trade replay
closure.

Therefore its old authorized code commit cannot be used for the forthcoming
replay-bound production execution.

A future execution-release authority must bind the exact committed code
checkpoint produced by the RED/GREEN replay-bound invocation implementation.

No production execution is authorized merely because this contract exists.

## Production destination

The only authorized production destination remains:

    results/strategy_research/generation_2c/
        portfolio_feasibility_result.json

It must remain absent throughout contract freeze and RED/GREEN development.

No RED or GREEN test may publish this artifact.

## RED-phase requirements

The next RED phase must establish at minimum that:

1. production invocation is bound to
   `ingest_generation2c_sized_trade_replay`;
2. caller-supplied `trades` are not part of the production invocation surface;
3. ingress executes before the Generation-2C runner;
4. runner receives exactly the tuple returned by verified ingress;
5. incorrect replay semantic identity is rejected before runner execution;
6. incorrect replay artifact identity is rejected before runner execution;
7. incorrect replay trade count is rejected before runner execution;
8. ingress failure prevents runner execution and publication;
9. no Generation-2B sizing recomputation occurs;
10. existing scientific authority remains frozen;
11. production destination remains absent.

RED tests must fail because the current invocation implementation has not yet
been rebound, not because existing scientific behavior is broken.

## GREEN-phase restriction

GREEN implementation may modify only the minimum production invocation
boundary required to satisfy the replay binding.

It must not modify frozen evaluator science merely to make tests pass.

It must not create the production artifact.

Production execution remains a later separately authorized milestone.

## Validation gate

Before committing GREEN implementation, validation must include:

- focused replay-bound invocation tests;
- sized-trade ingress tests;
- existing production invocation tests as applicable to the corrected surface;
- full Generation-2C regression;
- replay artifact SHA-256 verification;
- historical Generation-2B SHA-256 verification;
- confirmation that the Generation-2C production artifact remains absent;
- `git diff --check`;
- exact change-scope review.

## Execution release requirement

Successful GREEN implementation does not itself authorize production
execution.

After GREEN is committed, a separate execution-release authority must freeze:

- committed replay-bound invocation code identity;
- committed ingress code authority;
- replay semantic identity;
- replay artifact identity;
- replay artifact SHA-256;
- historical Generation-2B authority;
- target risk;
- strategy family;
- canonical production destination.

Only after that release is committed may an actual Generation-2C production
invocation be considered.

## Interpretation boundary

This contract changes input provenance authority only.

It does not change the scientific question answered by Generation-2C.

It does not authorize portfolio optimization, capital allocation, leverage
recommendations, broker modeling, or deployment decisions.

## Next milestone

The next authorized milestone is:

    Generation-2C Replay-Bound Production Invocation RED phase
