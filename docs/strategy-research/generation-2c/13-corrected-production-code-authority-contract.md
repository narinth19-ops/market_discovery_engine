# Generation-2C Corrected Production Code Authority Contract

Status: `FROZEN — CORRECTED AUTHORITY IMPLEMENTATION NOT YET AUTHORIZED`

## Decision

Generation-2C production execution remains blocked until the
self-referential repository-HEAD authority gate is replaced by a
non-self-referential immutable code-authority mechanism.

This correction changes only execution/code authority.

It does not change any Generation-2C scientific semantics, replay evidence,
strategy family, target risk, evaluator, runner, canonical result semantics,
publication semantics, or Generation-2B upstream authority.

## Confirmed defect being corrected

The superseded authority rule requires:

    repository HEAD == embedded authorized code commit

That requirement is self-referential because modifying the source to embed a
new commit identity changes the Git commit that contains those source bytes.

No correction may require a Git commit to contain its own commit hash.

## Historical implementation provenance

The replay-bound Generation-2C production invocation implementation was
introduced at:

    f3644379521680b44f4da55623a7a7b7f74a67ff

That commit remains provenance evidence.

It is not the runtime repository-HEAD equality target.

## Corrected immutable implementation authority

Production execution authority is defined by exact SHA-256 identities of the
production-relevant source bytes.

No textual, AST, import, whitespace, formatting, or semantic normalization is
authorized.

### Production invocation

    path:
        src/research/strategy/generation2c_production_invocation.py

    sha256:
        cadb75d74f3f55056e80c54865622d18070149e27cb2490c09a1953a0591157a

### Sized-trade replay ingress

    path:
        src/research/strategy/generation2c_sized_trade_replay_ingress.py

    sha256:
        85608ba0badb4c6bd68f50e219074b5fa2344ba8b0499eef4445458d6139b7ec

### Portfolio-feasibility runner

    path:
        src/research/strategy/generation2c_portfolio_feasibility_runner.py

    sha256:
        1b0eb74a7fc304d75bd9fb3c021803638d918580cf41e188a121945a432d4173

### Portfolio-feasibility evaluator

    path:
        src/research/strategy/generation2c_portfolio_feasibility_evaluator.py

    sha256:
        dd72297e0d58534ad898b688315a22be460cfc42ef454f56afdd647109817197

### Canonical result boundary

    path:
        src/research/strategy/generation2c_portfolio_feasibility_result.py

    sha256:
        a2d7edcfbdd7ad6aa4357cf2257b6b934fa06faaf7cb39af54bfce71de0c05ff

### Publication boundary

    path:
        src/research/strategy/generation2c_portfolio_feasibility_publication.py

    sha256:
        0fe119bbb7c8a33e995f63094639943a587db8907e48b519a2ca428c0899dd99

Every production execution must verify all six exact byte identities before
scientific evaluation.

Any mismatch terminates execution.

## Repository execution-state authority

The repository used for production execution must still satisfy:

1. the authorized research branch;
2. a clean working tree;
3. no tracked production-source modification;
4. no untracked production-relevant replacement or shadow artifact.

Repository HEAD remains execution provenance.

Repository HEAD is not scientific implementation identity.

Later committed authority contracts, tests, defect records, release records,
or execution records may therefore exist after the frozen scientific
implementation without invalidating production authority, provided all frozen
production source-byte identities remain exact.

## Frozen production path

The only authorized Generation-2C path remains:

    verified Generation-2B sized-trade replay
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

Caller-supplied trades remain prohibited.

No Generation-2B sizing recomputation is authorized.

## Frozen replay authority

The only authorized replay artifact remains:

    results/strategy_research/generation_2b/
        trade_level_sizing_replay.json

Its exact SHA-256 remains:

    863ebbe8cf601bcca232075cd278f8888dfe38c748529fe7382ba959ca68f523

Its semantic identity remains:

    sha256:8850434c5a2d6aa21f91e53b60181c02527566cdd1b75b49ccf69b052171a182

Its replay authority identity remains:

    sha256:0da17b25695ea103e578d2678762297df9bc34a4c082ad7155490008da61ac6f

Its frozen trade count remains:

    584914

## Frozen historical Generation-2B authority

The historical Generation-2B artifact remains:

    results/strategy_research/generation_2b/
        corrected_execution_result.json

Its exact SHA-256 remains:

    2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

Its semantic identity remains:

    sha256:4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393

## Frozen Generation-2C scientific authority

Target risk remains exactly:

    "0.001"

The frozen nine-strategy family and order remain unchanged.

No strategy, trade, timestamp, multiplier, target risk, quantile, ordering,
diagnostic definition, or scientific parameter may change under this
correction.

## Verify-before-evaluate corrected gate

Before any Generation-2C scientific evaluator executes, the corrected
production invocation must verify:

1. repository root is valid;
2. branch authority is exact;
3. working tree is clean;
4. all six production source-byte SHA-256 identities are exact;
5. replay artifact path is exact;
6. replay artifact SHA-256 is exact;
7. replay semantic identity is exact;
8. replay authority identity is exact;
9. replay trade count is exactly 584914;
10. historical Generation-2B SHA-256 is exact;
11. historical Generation-2B semantic identity is exact;
12. target risk is exactly `"0.001"`;
13. strategy family and order are exact;
14. sized-trade ingress completes and returns the exact frozen ingress type;
15. ingress replay identities and trade count are exact.

Failure of any verification must occur before runner evaluation.

## Verify-before-publication

The existing publication authority remains unchanged.

Before filesystem publication, the invocation must continue to enforce:

- exact runner-result type;
- exact canonical result boundary;
- exact semantic result identity;
- frozen upstream authority;
- frozen strategy family;
- frozen target risk;
- complete in-memory canonical serialization;
- canonical destination;
- write-once / idempotency / collision semantics.

## Canonical destination

The only authorized destination remains:

    results/strategy_research/generation_2c/
        portfolio_feasibility_result.json

It must remain absent until corrected authority implementation and release
closure are complete.

## Prohibited correction behavior

This correction does not authorize:

- disabling implementation verification;
- accepting arbitrary production source bytes;
- accepting a dirty working tree;
- restoring caller-supplied trades;
- recomputing position multipliers;
- modifying replay evidence;
- filtering trades;
- changing strategy membership;
- changing target risk;
- changing Generation-2C science;
- result-dependent adaptation;
- production execution before corrected RED and GREEN closure.

## Supersession boundary

This contract supersedes only the literal repository-HEAD equality mechanism
used by earlier Generation-2C production authority.

The historical contracts and defect record remain authoritative evidence of
the audit trail.

All non-conflicting scientific, upstream, ingress, runner, result, and
publication requirements remain frozen.

## Production status

Generation-2C production execution remains:

    BLOCKED

No production execution is authorized by this document alone.

## Required closure sequence

Before production may resume:

1. this corrected authority contract must be committed;
2. corrected authority RED tests must be added and committed;
3. GREEN implementation must replace the self-referential HEAD gate;
4. focused corrected-authority tests must pass;
5. full Generation-2C regression must pass;
6. all upstream artifacts must remain byte-identical;
7. production destination must remain absent;
8. a corrected execution-release authority must be frozen;
9. final read-only preflight must prove the complete corrected authority chain.

## Next milestone

The next authorized milestone is:

    Generation-2C Corrected Production Code Authority RED Phase
