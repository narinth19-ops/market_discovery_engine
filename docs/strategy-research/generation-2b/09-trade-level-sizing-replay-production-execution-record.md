# Generation-2B Trade-Level Sizing Replay Production Execution Record

Status: `COMPLETED — NEWLY AUTHORIZED REPLAY EVIDENCE`

## Execution classification

This record documents the authorized one-time production execution of the
Generation-2B trade-level sizing replay.

The resulting trade-level values are newly authorized deterministic replay
evidence.

They are not represented as recovered historical transient evidence.

## Repository execution authority

Production execution occurred from:

    branch =
        feature/interaction-discovery

    repository_head =
        962b7df5b28425b159734f0952ab07dcdf903782

## Scientific replay authority

    scientific_replay_commit =
        f07f15abfe4c3fdd16134bbaeba893fca18cf5db

    replay_authority_identity =
        sha256:0da17b25695ea103e578d2678762297df9bc34a4c082ad7155490008da61ac6f

## Execution-release authority

    execution_release_commit =
        4ad32ae74be63b0b5c6bacd1f327a4da7f0e1a15

    execution_release_authority_identity =
        sha256:5295da97f54d18f8d9fdc648d6bfcc57b6a6ddc0a207781617612b632a685e81

## Production invocation authority

    production_invocation_commit =
        fb2e52a3d5b2b1df8f6b811e4dc06b58316c3085

    invocation_authority_identity =
        sha256:42e5d8c82e6c76fffee38dfb632fef903caac05d6cd1005206cd33e6f1e3fada

## Production execution release authority

    production_execution_release_contract_commit =
        962b7df5b28425b159734f0952ab07dcdf903782

    production_execution_release_authority_identity =
        sha256:84dad531c3277f2ecd480acaf69a2247bf372316d1cbf2c8086f9884bbdb1927

## Frozen upstream Generation-2B authority

Historical Generation-2B artifact:

    results/strategy_research/generation_2b/
        corrected_execution_result.json

Historical artifact SHA-256:

    2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

Historical semantic result identity:

    sha256:4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393

The historical Generation-2B artifact remained byte-identical throughout the
production replay.

## Replay production artifact

Canonical production destination:

    results/strategy_research/generation_2b/
        trade_level_sizing_replay.json

Observed replay semantic identity:

    sha256:8850434c5a2d6aa21f91e53b60181c02527566cdd1b75b49ccf69b052171a182

Observed replay artifact byte identity:

    sha256:863ebbe8cf601bcca232075cd278f8888dfe38c748529fe7382ba959ca68f523

Observed raw file SHA-256:

    863ebbe8cf601bcca232075cd278f8888dfe38c748529fe7382ba959ca68f523

Observed serialized artifact size:

    260624357 bytes

Observed trade count:

    584914

Publication disposition:

    published = True

## Source inventory

The production replay consumed exactly the frozen nine-strategy family and
584,914 frozen source ledger rows.

All source ledger SHA-256 identities were verified before replay.

The exact strategy-major source inventory was:

    STRAT_G1_0001_V1 = 59448
    STRAT_G1_0013_V1 = 82522
    STRAT_G1_0002_V1 = 29376
    STRAT_G1_0016_V1 = 64972
    STRAT_G1_0019_V1 = 55933
    STRAT_G1_0024_V1 = 18403
    STRAT_G1_0027_V1 = 87177
    STRAT_G1_0023_V1 = 75985
    STRAT_G1_0022_V1 = 111098

Total:

    584914

## Reconciliation

The replay was required to reconcile exactly against the frozen Generation-2B
per-strategy aggregate sizing evidence for:

- trade count;
- minimum position multiplier;
- maximum position multiplier;
- mean position multiplier;
- median position multiplier;
- minimum ATR fraction;
- maximum ATR fraction;
- mean ATR fraction;
- median ATR fraction.

Production execution completed successfully, therefore every frozen
reconciliation requirement passed.

## Decimal authority

The replay executed under the explicitly frozen Decimal context defined by the
Generation-2B Trade-Level Sizing Replay Authority Contract.

This execution does not claim that the frozen Decimal context was historically
preserved during the original transient Generation-2B execution.

## Generation-2C boundary

Generation-2C production execution did not occur during this replay.

At completion of this execution:

    results/strategy_research/generation_2c/
        portfolio_feasibility_result.json

remained absent.

The previous Generation-2C input-authority blocker may not simply be deleted.

A downstream Generation-2C ingress authority must explicitly bind this new
replay artifact by both semantic identity and serialized artifact identity
before Generation-2C production invocation is authorized.

## Next milestone

The next authorized milestone is:

    Generation-2C Sized-Trade Replay Ingress Authority Contract

That boundary must consume the new replay artifact as immutable upstream
authority and translate its trade rows into Generation-2C `ExposureTrade`
values without recomputing sizing.
