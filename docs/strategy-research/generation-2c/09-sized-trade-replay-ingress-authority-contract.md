# Generation-2C Sized-Trade Replay Ingress Authority Contract

Status: `FROZEN — INGRESS IMPLEMENTATION NOT YET AUTHORIZED`

## Authority boundary

This contract reopens the previously blocked Generation-2C production-input
boundary by binding Generation-2C ingress to the immutable Generation-2B
trade-level sizing replay artifact.

This contract is subordinate to:

    docs/strategy-research/generation-2c/00-portfolio-feasibility-design.md
    docs/strategy-research/generation-2c/01-distribution-summary-contract.md
    docs/strategy-research/generation-2c/02-concentration-diagnostics-contract.md
    docs/strategy-research/generation-2c/03-contiguous-exposure-episode-contract.md
    docs/strategy-research/generation-2c/04-canonical-result-contract.md
    docs/strategy-research/generation-2c/05-execution-runner-contract.md
    docs/strategy-research/generation-2c/06-publication-artifact-contract.md
    docs/strategy-research/generation-2c/07-production-invocation-authority-contract.md
    docs/strategy-research/generation-2c/08-blocked-production-input-authority.md

and to the Generation-2B replay authority chain:

    docs/strategy-research/generation-2b/
        05-trade-level-sizing-replay-authority-contract.md
    docs/strategy-research/generation-2b/
        06-trade-level-sizing-replay-execution-release-contract.md
    docs/strategy-research/generation-2b/
        07-trade-level-sizing-replay-production-invocation-authority-contract.md
    docs/strategy-research/generation-2b/
        08-trade-level-sizing-replay-production-execution-release-authority-contract.md
    docs/strategy-research/generation-2b/
        09-trade-level-sizing-replay-production-execution-record.md

This contract authorizes only deterministic ingress translation from the
frozen Generation-2B replay artifact into Generation-2C `ExposureTrade`
objects.

It does not authorize Generation-2C scientific execution yet.

## Frozen replay artifact authority

The only authorized upstream replay artifact is:

    results/strategy_research/generation_2b/
        trade_level_sizing_replay.json

Its exact artifact SHA-256 is:

    863ebbe8cf601bcca232075cd278f8888dfe38c748529fe7382ba959ca68f523

Its exact artifact identity is:

    sha256:863ebbe8cf601bcca232075cd278f8888dfe38c748529fe7382ba959ca68f523

Its exact semantic replay identity is:

    sha256:8850434c5a2d6aa21f91e53b60181c02527566cdd1b75b49ccf69b052171a182

Its replay authority identity is:

    sha256:0da17b25695ea103e578d2678762297df9bc34a4c082ad7155490008da61ac6f

No alternate replay artifact, replay semantic identity, or byte identity may
be substituted.

## Frozen historical Generation-2B authority

The replay artifact remains subordinate to the historical Generation-2B
artifact:

    results/strategy_research/generation_2b/
        corrected_execution_result.json

whose exact SHA-256 remains:

    2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

and whose semantic identity remains:

    sha256:4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393

Generation-2C ingress must verify that the replay artifact declares and
preserves that same frozen upstream authority.

## Frozen trade inventory

The authorized replay contains exactly:

    trade_count = 584914

The frozen strategy family and order are:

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

The ingress layer must preserve every one of the 584,914 replay trade rows.

No row may be dropped, inserted, deduplicated, repaired, or synthesized.

## Frozen replay trade source fields

Each authorized replay trade preserves:

    strategy_id
    source_ledger_identity
    source_row_index
    signal_timestamp
    entry_timestamp
    exit_timestamp
    entry_price
    atr_at_signal
    atr_fraction
    position_multiplier

Generation-2C ingress may consume only the fields required by `ExposureTrade`:

    strategy_id
    signal_timestamp
    entry_timestamp
    exit_timestamp
    position_multiplier

The remaining replay fields are provenance and audit evidence and must not be
used to recompute or alter Generation-2C exposure semantics.

## Exact translation mapping

The only authorized mapping is:

    ExposureTrade.strategy_id
        <- replay_trade.strategy_id

    ExposureTrade.signal_timestamp
        <- parse replay_trade.signal_timestamp exactly

    ExposureTrade.entry_timestamp
        <- parse replay_trade.entry_timestamp exactly

    ExposureTrade.exit_timestamp
        <- parse replay_trade.exit_timestamp exactly

    ExposureTrade.position_multiplier
        <- Decimal(replay_trade.position_multiplier)

No alternate mapping is authorized.

## Timestamp parsing

Replay timestamps are canonical naive ISO-8601 strings at minute resolution.

Ingress must parse them deterministically into naive Python `datetime`
instances without timezone attachment or conversion.

For canonical replay strings such as:

    2016-01-04T03:31:00

the resulting `datetime` must represent exactly the same calendar fields.

Ingress must reject:

- malformed timestamps;
- timezone-bearing timestamps;
- timestamps requiring normalization;
- non-canonical alternate representations;
- signal timestamp not strictly before entry;
- entry timestamp after exit.

Ingress must not infer timezone.

## Position multiplier translation

`position_multiplier` must be constructed only by:

    Decimal(replay_trade.position_multiplier)

This is representation translation only.

Generation-2C ingress must not use:

    entry_price
    atr_at_signal
    atr_fraction
    target_risk_fraction

to derive, validate by recomputation, normalize, round, quantize, cap, floor,
or otherwise alter the supplied replay multiplier.

Generation-2C must not call Generation-2B sizing evaluator functions.

The replay artifact is the authoritative trade-level multiplier evidence.

## No scientific recomputation

Generation-2C ingress must not recompute:

    atr_fraction
    position_multiplier
    sizing aggregates
    normalized returns
    Generation-2B reconciliation

It must not call:

    evaluate_generation2b_sizing_trade
    replay_generation2b_trade_level_sizing
    Generation-2B execution evaluators

The ingress boundary is representation translation only.

## Ordering

The output `ExposureTrade` tuple must preserve exact replay trade order.

The replay ordering is strategy-major in the frozen nine-strategy order and,
within strategy, original source-row order.

Generation-2C ingress must not:

- sort by signal timestamp;
- sort by entry timestamp;
- sort by exit timestamp;
- sort by position multiplier;
- group or regroup trades;
- deduplicate rows.

The runner may perform only ordering already authorized by its own frozen
contract after ingress is complete.

## Duplicate handling

If duplicate replay trade rows exist, they must remain distinct.

`source_ledger_identity` and `source_row_index` provide immutable provenance.

Ingress must not use semantic-field equality as a reason to remove rows.

## Verify-before-materialization

Before creating any `ExposureTrade`, ingress must verify:

1. replay artifact path is exact;
2. replay file byte SHA-256 is exact;
3. replay semantic identity is exact;
4. replay authority identity is exact;
5. historical Generation-2B semantic identity is exact;
6. historical Generation-2B artifact identity is exact;
7. historical Generation-2B artifact SHA-256 is exact;
8. target risk is `"0.001"`;
9. strategy family and order are exact;
10. ledger identities are exact;
11. trade count is exactly `584914`;
12. trades collection length equals declared trade count;
13. each trade structure is exact;
14. each source row index and source ledger identity are valid under frozen
    replay provenance;
15. all required strings parse without scientific recomputation.

Failure of any verification must produce no partial authoritative ingress
result.

## Output carrier

A future ingress operation may return an immutable result carrier containing
at minimum:

    replay_semantic_identity
    replay_artifact_identity
    trade_count
    trades

where:

    trades: tuple[ExposureTrade, ...]

The returned tuple must contain exactly 584,914 items.

The carrier must expose no mutable state.

## Determinism

Given identical replay bytes, ingress implementation, and runtime-supported
standard-library parsing semantics, the resulting ordered `ExposureTrade`
tuple must be identical field-for-field.

No volatile runtime value may enter the ingress result.

## Prohibited adaptations

Ingress must not:

- alter strategy IDs;
- alter timestamps;
- alter multipliers;
- recompute multipliers;
- round or quantize multipliers;
- remove large or small multipliers;
- filter trades by date;
- filter trades by strategy;
- filter trades by concurrency;
- filter trades by observed Generation-2C results;
- add portfolio weights;
- add leverage caps;
- add broker assumptions;
- change target risk;
- synthesize missing trades.

## Relationship to prior blocker

The prior blocker record correctly stated that Generation-2C production could
resume only after an immutable trade-level sized Generation-2B artifact was
authorized and published.

That closure now exists through the Generation-2B trade-level sizing replay
authority chain and the observed production artifact:

    semantic replay identity:
        sha256:8850434c5a2d6aa21f91e53b60181c02527566cdd1b75b49ccf69b052171a182

    artifact identity:
        sha256:863ebbe8cf601bcca232075cd278f8888dfe38c748529fe7382ba959ca68f523

This contract therefore closes only the missing input-evidence condition.

It does not retroactively redefine the replay as historically preserved
trade-level evidence. The replay remains newly authorized deterministic replay
evidence.

## Generation-2C execution status

Generation-2C production execution remains unauthorized until:

1. this ingress authority contract is committed;
2. ingress RED tests exist;
3. ingress GREEN implementation passes;
4. the exact replay artifact remains byte-identical;
5. a new Generation-2C production execution authority binds the ingress
   implementation and observed replay identities;
6. the existing Generation-2C production destination remains absent before
   first execution.

The canonical Generation-2C production destination remains:

    results/strategy_research/generation_2c/
        portfolio_feasibility_result.json

## Next milestone

The next authorized milestone is:

    Generation-2C Sized-Trade Replay Ingress RED phase
