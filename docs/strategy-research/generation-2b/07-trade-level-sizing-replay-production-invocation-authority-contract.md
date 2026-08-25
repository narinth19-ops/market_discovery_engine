# Generation-2B Trade-Level Sizing Replay Production Invocation Authority Contract

Status: `FROZEN — PRODUCTION REPLAY NOT YET EXECUTED`

## Purpose

This contract freezes production invocation authority for the additive
Generation-2B trade-level sizing replay. It binds the already frozen scientific
replay implementation to the already frozen execution-release orchestration.

The future artifact will contain newly authorized deterministic replay
evidence. It will not contain recovered historical transient trade-level
evidence. The historical Generation-2B artifact remains immutable, and
successful replay does not redefine its semantic result.

This contract does not implement production invocation, execute the replay,
publish the replay artifact, or authorize Generation-2C execution.

## Production invocation scientific authority identity

The frozen production invocation scientific authority identity is:

    sha256:42e5d8c82e6c76fffee38dfb632fef903caac05d6cd1005206cd33e6f1e3fada

It is the SHA-256 of the UTF-8 canonical JSON serialization of the invocation
authority preimage, with sorted keys, compact separators, and no trailing
newline:

    json.dumps(
        invocation_preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

The invocation preimage contains exactly:

- `invocation_version = 1`;
- `authority_type =
  "generation2b_trade_level_sizing_replay_production_invocation"`;
- `execution_semantics = "one_authorized_production_replay"`;
- the scientific replay and execution-release commits frozen below;
- replay and execution-release scientific authority identities;
- all upstream historical identities and hashes;
- exact strategy, ledger, per-ledger row-count, and total-row authorities;
- target risk and complete Decimal-context authority;
- the canonical production destination.

The identity excludes itself, any future thin invocation implementation
commit, and every result identity observable only after execution.

## Three distinct authority layers

Production replay preserves three distinct authorities:

1. Scientific replay implementation authority:

       f07f15abfe4c3fdd16134bbaeba893fca18cf5db

2. Execution-release orchestration code authority:

       4ad32ae74be63b0b5c6bacd1f327a4da7f0e1a15

3. Production invocation scientific authority:

       sha256:42e5d8c82e6c76fffee38dfb632fef903caac05d6cd1005206cd33e6f1e3fada

The orchestration commit does not replace or redefine the scientific replay
commit. The invocation authority binds both without merging their meanings.

## Authorized execution-release commit

The only authorized execution-release orchestration commit is:

    authorized_execution_release_commit =
        4ad32ae74be63b0b5c6bacd1f327a4da7f0e1a15

Production invocation from any different orchestration implementation must
fail before replay evaluation or filesystem publication.

A separate thin production invocation module does not yet exist. This contract
authorizes its RED/GREEN development but cannot freeze its future commit.
After that module is GREEN and committed, a final execution binding must freeze:

    authorized_production_invocation_commit

The real production replay is prohibited until that final binding is committed
and both code checkpoints are verified. This avoids a circular requirement in
which invocation code must exist before its contract authorizes development.

## Frozen scientific replay authority

Scientific replay implementation commit:

    f07f15abfe4c3fdd16134bbaeba893fca18cf5db

Replay authority identity:

    sha256:0da17b25695ea103e578d2678762297df9bc34a4c082ad7155490008da61ac6f

Execution-release scientific authority identity:

    sha256:5295da97f54d18f8d9fdc648d6bfcc57b6a6ddc0a207781617612b632a685e81

Production invocation must not redefine target risk, Decimal context, sizing
equation, strategy family, ledger family, source ordering, canonical replay
serialization, semantic identity, publication semantics, or aggregate
reconciliation fields.

## Frozen upstream historical authority

Corrected Generation-2B execution manifest identity:

    sha256:d9b48ce549102049cace185852ae1a926c0eb604b92d40854bdb76c9888a3cfc

Generation-2A normalized result identity:

    sha256:6f3fe56780e5b203bf7bc7034561859d961bede85a342ce871b38a6cbf4517e9

Corrected Phase-2B batch result identity:

    sha256:c4f72c963e320bc6a5e4c0c910519d53af61667a315705fe19019ed700fb8ed0

Generation-2B sizing evaluator code identity:

    sha256:a6fd8d72e6a286064349ada84fee0fe571cd5e60dfe149f35caa3511eef33a5b

Historical Generation-2B semantic result identity:

    sha256:4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393

Historical Generation-2B artifact byte identity:

    sha256:2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

Historical Generation-2B artifact file SHA-256:

    2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

Historical artifact path:

    results/strategy_research/generation_2b/
        corrected_execution_result.json

Target risk:

    "0.001"

No alternate upstream artifact or identity may be substituted. Production
replay must never modify the historical artifact.

## Frozen strategy, ledger, and row authority

The exact ordered strategy, ledger identity, and row count are:

    STRAT_G1_0001_V1
        sha256:e9f9985b2d2bcd8895ea2ae6a78a14eafd8c78f7fde0965c4a19591bd08942f3
        rows = 59448
    STRAT_G1_0013_V1
        sha256:88823b7f068cb3a7a500f66b026bbf709482dea32f5e4d23a1fb9ba85700628c
        rows = 82522
    STRAT_G1_0002_V1
        sha256:5ea839fda066d9b8116f2fe9f283325306d841b9f51e8d9a013df751c805ed5b
        rows = 29376
    STRAT_G1_0016_V1
        sha256:1914ec65262203981fab756fcb4a4102edc8ef2c46e3e00df798f60f9a353911
        rows = 64972
    STRAT_G1_0019_V1
        sha256:4012627caa347c74b5254e308b7ebcb99f0e617ea180f152f9fd06f4081e981e
        rows = 55933
    STRAT_G1_0024_V1
        sha256:27c5edfc8336cb55550d812d755156404fe9e074fcb02c42c96e9b6a263f7271
        rows = 18403
    STRAT_G1_0027_V1
        sha256:d979bece61f5c10d116b665eb367940df1d34439a6f06c8b8a0bfe70fb2c3aeb
        rows = 87177
    STRAT_G1_0023_V1
        sha256:0daad5d5e42ee818772b1cee9b2ce7e4b03286ced99aa252d3b576ffdc8a909d
        rows = 75985
    STRAT_G1_0022_V1
        sha256:20f034d347a6caf6050787b951c7fc6bf9982fac4fa08b61bd8a84c7a6b40e13
        rows = 111098

Total source rows:

    584914

Source directory:

    results/strategy_research/phase_2b/
        e5376b7e3890bf3663910f5344f0f632857f0ccbfce650ff9efa906b507d8abc/
        trade_ledgers/

No strategy, ledger, or row may be added, omitted, replaced, reordered,
deduplicated, merged, filtered, synthesized, or repaired. Within each strategy,
exact CSV source-row order and zero-based source-row indexes are authoritative.
Timestamp sorting is prohibited.

## Frozen Decimal authority

Invocation must reference and verify the existing replay Decimal authority:

    precision = 28
    rounding = ROUND_HALF_EVEN
    Emin = -999999
    Emax = 999999
    capitals = 1
    clamp = 0
    flags_clear_scope = before_each_trade

Enabled traps:

    InvalidOperation
    DivisionByZero
    Overflow

Disabled traps:

    Underflow
    Subnormal
    Inexact
    Rounded
    Clamped
    FloatOperation

The scientific equation remains exactly:

    atr_fraction = atr_at_signal / entry_price

    position_multiplier = Decimal("0.001") / atr_fraction

Ambient Decimal state must not affect replay. Invocation may verify authority
but must not independently implement or alter arithmetic.

## Authorized production path

The only authorized path is:

    frozen nine Generation-2B ledgers
        -> verified deterministic source-row ingress
        -> generation2b_trade_level_sizing_replay scientific boundary
        -> immutable replay semantic result
        -> generation2b_trade_level_sizing_replay_execution_release boundary
        -> exact historical aggregate reconciliation
        -> canonical replay serialization
        -> canonical replay publication

The invocation layer must not calculate `atr_fraction` or
`position_multiplier`, reconstruct an independent replay result, bypass the
frozen release boundary, or invoke Generation-2C.

## Verify-before-evaluate gate

Before the first of 584,914 trade calculations, production invocation must
verify:

1. release orchestration code equals
   `4ad32ae74be63b0b5c6bacd1f327a4da7f0e1a15`;
2. thin production invocation code equals the future final execution binding;
3. scientific replay code equals
   `f07f15abfe4c3fdd16134bbaeba893fca18cf5db`;
4. invocation scientific authority identity recomputes exactly;
5. execution-release and replay authority identities recompute exactly;
6. historical G2B artifact file SHA-256 is exact;
7. every upstream semantic, artifact, manifest, and evaluator identity is
   exact;
8. all nine ledger file paths and byte identities are exact;
9. every per-ledger row count and total 584,914-row count is exact;
10. strategy family and order are exact;
11. source-row index and original-order authority are complete;
12. target risk is exactly `"0.001"`;
13. the complete Decimal-context authority is exact;
14. canonical destination is absent or eligible for byte-identical
    idempotency verification;
15. working tree and repository execution state contain no unauthorized
    production-relevant changes.

Any mismatch terminates before scientific replay arithmetic.

## Reconciliation and verify-before-publication gate

The release boundary must reconcile all nine strategies exactly for:

    trade_count
    minimum_position_multiplier
    maximum_position_multiplier
    mean_position_multiplier
    median_position_multiplier
    minimum_atr_fraction
    maximum_atr_fraction
    mean_atr_fraction
    median_atr_fraction

Before the first persistent filesystem mutation, invocation must verify:

1. replay completed for exactly 584,914 ordered rows;
2. replay returned the exact immutable replay result type;
3. all required aggregate reconciliation passed exactly;
4. semantic replay identity recomputes exactly;
5. canonical serialization succeeds entirely in memory;
6. artifact byte identity is computed from exact serialized bytes;
7. destination state satisfies collision and idempotency authority.

Aggregate reconciliation confirms compatibility with frozen historical
aggregate authority. It does not prove that replayed individual multipliers
equal historically discarded transient values.

## Canonical production destination

The only authorized destination is:

    results/strategy_research/generation_2b/
        trade_level_sizing_replay.json

No alternate or timestamped final filename is authorized.

Destination behavior is:

- absent destination permits first publication after all gates pass;
- exact byte-identical destination permits idempotent success without rewrite;
- differing existing bytes cause explicit collision failure without overwrite;
- append, merge, replacement, truncation, or in-place repair are prohibited.

After publication, invocation must verify exact destination bytes, artifact
byte identity, file SHA-256, semantic identity, and absence of leaked temporary
or alternate files.

## Single production invocation and retry semantics

This authority permits exactly one scientific replay specification. It does
not authorize alternative contexts, target risks, formulas, ledger sets,
strategy families, row subsets, or parameter grids.

A technical retry is permitted only when:

- no code or scientific authority changed;
- no input bytes, row counts, or ordering changed;
- no Decimal semantics or target risk changed;
- no strategy or ledger authority changed;
- no result-dependent adaptation occurred;
- an existing destination is absent or byte-identical.

Observed output may not authorize tuning or an alternate replay. Collision is a
failure, not permission to overwrite.

## Scientific interpretation boundary

The produced multipliers are:

    newly authorized deterministic replay evidence

They are not:

    recovered historical per-trade evidence

Aggregate reconciliation does not change this interpretation. The replay is
additive companion evidence and does not replace historical Generation-2B
authority.

## Success execution record

After successful production replay, create an immutable record containing
observed facts only:

- production invocation scientific authority identity;
- final thin invocation code authority;
- scientific replay and execution-release commits;
- replay and execution-release scientific authority identities;
- all upstream historical identities and G2B file SHA-256;
- nine ledger identities and exact per-ledger row counts;
- total row count and Decimal-context description;
- target risk;
- replay semantic result identity;
- replay artifact byte identity and exact output file SHA-256;
- canonical output path;
- complete reconciliation status;
- execution disposition and verification tests.

Replay semantic and artifact identities must be observed from execution. They
must not be invented or predeclared.

## Failure record

Failed production invocation must record its terminal stage distinctly:

- `CODE_AUTHORITY_FAILURE`;
- `UPSTREAM_AUTHORITY_FAILURE`;
- `LEDGER_BYTE_MISMATCH`;
- `ROW_COUNT_MISMATCH`;
- `DECIMAL_CONTEXT_FAILURE`;
- `INGRESS_FAILURE`;
- `SCIENTIFIC_REPLAY_FAILURE`;
- `RECONCILIATION_FAILURE`;
- `SEMANTIC_IDENTITY_FAILURE`;
- `SERIALIZATION_FAILURE`;
- `PUBLICATION_FAILURE`;
- `COLLISION_FAILURE`.

Failure never authorizes changing scientific authority or frozen inputs. It
must not modify the historical G2B artifact or any source ledger.

## Execution gate

Real production replay remains prohibited until all conditions hold:

1. this contract is committed;
2. production invocation RED tests exist and fail only because invocation
   implementation is absent or incomplete;
3. GREEN thin production invocation implementation exists and is committed;
4. a final execution binding freezes that thin invocation commit;
5. all focused and regression tests are GREEN;
6. historical G2B authority remains byte-identical;
7. production replay artifact remains absent before first authorized run;
8. working tree is clean and repository execution state is authorized.

This contract alone does not permit execution.

## Downstream Generation-2C boundary

Replay publication does not itself unblock Generation-2C. A later separate
Generation-2C ingress authority must bind the observed replay semantic and
artifact identities and define deterministic translation into `ExposureTrade`
values. Generation-2C must consume preserved replay multipliers and must never
recompute sizing.

## Next milestone

After this contract is committed, the only authorized next milestone is:

    GENERATION-2B TRADE-LEVEL SIZING REPLAY
    PRODUCTION INVOCATION RED PHASE

That phase may create tests only. It may not execute production replay, create
the replay artifact, or modify Generation-2C.
