# Generation-2C Replay-Bound Production Execution Release Authority Contract

Status: `FROZEN — PRODUCTION EXECUTION NOT YET PERFORMED`

## Authority boundary

This contract authorizes the final release boundary required before one
Generation-2C production execution may occur.

It is subordinate to the complete frozen Generation-2C contract chain,
including:

- portfolio-feasibility scientific design;
- distribution, concentration, and contiguous-exposure contracts;
- canonical result contract;
- execution runner contract;
- publication artifact contract;
- production invocation authority;
- blocked-input record;
- sized-trade replay ingress authority;
- replay-bound production execution authority.

It also remains subordinate to the complete Generation-2B trade-level sizing
replay authority chain and observed production replay artifact.

This contract does not itself execute Generation-2C.

## Authorized implementation checkpoint

The exact replay-bound Generation-2C production invocation implementation is:

    git_commit =
        f3644379521680b44f4da55623a7a7b7f74a67ff

No alternate invocation implementation is authorized.

The implementation must retain the frozen path:

    verified replay artifact
        ->
    ingest_generation2c_sized_trade_replay
        ->
    Generation2CSizedTradeReplayIngressResult
        ->
    run_generation2c_portfolio_feasibility
        ->
    canonical Generation-2C result
        ->
    publish_generation2c_portfolio_feasibility_result

Caller-supplied trade tuples are not authorized.

## Frozen replay artifact authority

The only authorized sized-trade replay artifact is:

    results/strategy_research/generation_2b/
        trade_level_sizing_replay.json

Its exact file SHA-256 is:

    863ebbe8cf601bcca232075cd278f8888dfe38c748529fe7382ba959ca68f523

Its exact artifact identity is:

    sha256:863ebbe8cf601bcca232075cd278f8888dfe38c748529fe7382ba959ca68f523

Its exact semantic replay identity is:

    sha256:8850434c5a2d6aa21f91e53b60181c02527566cdd1b75b49ccf69b052171a182

Its replay scientific authority identity remains:

    sha256:0da17b25695ea103e578d2678762297df9bc34a4c082ad7155490008da61ac6f

The artifact contains exactly:

    trade_count = 584914

No alternate replay artifact is authorized.

## Frozen historical Generation-2B authority

The historical Generation-2B canonical artifact remains:

    results/strategy_research/generation_2b/
        corrected_execution_result.json

Its exact SHA-256 remains:

    2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

Its exact semantic identity remains:

    sha256:4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393

This authority must remain byte-identical before and after Generation-2C
execution.

## Frozen Generation-2C scientific authority

The frozen target risk fraction remains:

    "0.001"

The frozen strategy family and order remain exactly:

    STRAT_G1_0001_V1
    STRAT_G1_0013_V1
    STRAT_G1_0002_V1
    STRAT_G1_0016_V1
    STRAT_G1_0019_V1
    STRAT_G1_0024_V1
    STRAT_G1_0027_V1
    STRAT_G1_0023_V1
    STRAT_G1_0022_V1

No strategy, trade, timestamp, multiplier, risk parameter, quantile, ordering,
or diagnostic definition may be altered.

## Verify-before-evaluate release gate

Before the first Generation-2C scientific evaluator is called, production
execution must verify:

1. repository branch is the authorized research branch;
2. repository HEAD is the release-authorized implementation checkpoint;
3. working tree is clean;
4. replay artifact path is exact;
5. replay artifact byte SHA-256 is exact;
6. replay semantic identity is exact;
7. replay authority identity is exact;
8. replay trade count is exactly 584914;
9. historical Generation-2B SHA-256 is exact;
10. historical Generation-2B semantic authority is exact;
11. target risk remains `"0.001"`;
12. strategy family and order remain exact;
13. canonical Generation-2C destination does not already contain differing
    bytes;
14. ingress completes successfully and returns the exact frozen ingress-result
    type.

Any failure stops execution before scientific evaluation.

## Verify-before-publication release gate

Before canonical filesystem publication, execution must verify:

1. runner returned the exact frozen runner-result type;
2. Generation-2C semantic identity recomputes exactly;
3. canonical result remains bound to frozen Generation-2B authority;
4. target risk remains exact;
5. strategy family remains exact;
6. complete canonical serialization succeeds in memory;
7. destination path is exactly the canonical Generation-2C path.

No alternate output is authorized.

## Canonical production destination

The only authorized production destination is:

    results/strategy_research/generation_2c/
        portfolio_feasibility_result.json

First publication is write-once.

If the destination already contains identical bytes, idempotent recognition is
permitted.

Differing bytes constitute a collision and must never be overwritten.

## One-time production execution semantics

This release authorizes one execution of the already frozen Generation-2C
scientific specification using the exact replay-bound input authority.

It does not authorize:

- result-dependent reruns;
- strategy selection after result inspection;
- input repair;
- multiplier recomputation;
- trade filtering;
- portfolio optimization;
- leverage optimization;
- parameter search;
- scientific redesign.

A technical retry is allowed only if all frozen authorities remain unchanged
and no result-dependent adaptation has occurred.

## Required execution record

After successful execution, an immutable execution record must preserve at
minimum:

- release-authorized code commit;
- replay artifact SHA-256;
- replay semantic identity;
- replay artifact identity;
- replay authority identity;
- replay trade count;
- historical Generation-2B SHA-256;
- historical Generation-2B semantic identity;
- target risk;
- frozen strategy family;
- observed Generation-2C semantic result identity;
- observed Generation-2C publication artifact identity;
- canonical output path;
- publication status.

Observed Generation-2C identities must not be invented or preregistered before
execution.

## Failure record requirement

If execution begins but fails, the failure must be recorded without changing
scientific authority.

The record must distinguish at minimum:

- repository authority failure;
- replay authority failure;
- historical Generation-2B authority failure;
- ingress failure;
- scientific evaluation failure;
- semantic identity failure;
- serialization failure;
- publication failure;
- collision failure.

## Interpretation boundary

Successful release and execution establishes only that the frozen
Generation-2C portfolio-feasibility diagnostics were produced under the exact
authorized replay-bound evidence chain.

It does not establish portfolio optimality, capital adequacy, broker
executability, safe leverage, future performance, or independent confirmation.

## Execution gate

Production execution may begin only after:

1. this contract is committed;
2. all Generation-2C tests pass;
3. replay artifact remains byte-identical;
4. historical Generation-2B remains byte-identical;
5. working tree is clean;
6. canonical Generation-2C destination is absent before first publication.

The next milestone is:

    Generation-2C Authorized One-Time Production Execution
