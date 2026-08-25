# Generation-2B Trade-Level Sizing Replay Execution-Release Contract

Status: `FROZEN — REPLAY NOT YET EXECUTED`

## Purpose

This contract freezes the scientific and operational authority required for
one future production execution of the additive Generation-2B trade-level
sizing replay.

The future output is newly authorized deterministic replay evidence. It is
not recovered historical transient trade-level evidence. The frozen historical
Generation-2B canonical artifact remains immutable, and the replay artifact is
additive companion evidence. Successful replay cannot redefine the historical
Generation-2B semantic result.

This document does not implement an execution launcher, invoke the replay, or
publish an artifact.

## Execution-release scientific authority identity

The frozen execution-release scientific authority identity is:

    sha256:5295da97f54d18f8d9fdc648d6bfcc57b6a6ddc0a207781617612b632a685e81

It is the SHA-256 of the UTF-8 JSON serialization of the release preimage,
using sorted keys, compact separators, and no trailing newline:

    json.dumps(
        release_preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

The release preimage contains exactly:

- `release_version = 1`;
- `authority_type =
  "generation2b_trade_level_sizing_replay_execution_release"`;
- `execution_semantics = "one_authorized_production_replay"`;
- the frozen replay implementation commit;
- the replay authority identity;
- every frozen upstream identity and hash in this contract;
- target risk, complete Decimal context, strategy order, ledger identities,
  and source row count;
- the canonical replay artifact destination.

The identity does not include itself or any observed replay result identity.

## Code authority and non-circular release

The authorized scientific replay implementation commit is exactly:

    authorized_replay_code_commit =
        f07f15abfe4c3fdd16134bbaeba893fca18cf5db

That checkpoint contains the frozen replay arithmetic, result boundary,
semantic identity, serialization, and publication implementation. No
scientific replay from another implementation commit is authorized.

The execution/release orchestration layer does not exist at this contract
checkpoint. This contract authorizes its RED/GREEN development but does not
pretend to know its future commit. After that implementation is GREEN and
committed, a separate invocation-authority document must freeze:

    authorized_release_orchestration_commit

Production execution requires both exact authorities:

1. scientific replay implementation commit frozen above;
2. release-orchestration commit frozen by the later invocation authority.

The launcher must verify both before evaluating the first trade. This
two-checkpoint model avoids requiring release code to exist before its own
authority contract permits development.

Until the later invocation authority is committed, production replay remains
unauthorized.

## Frozen replay scientific authority

Replay authority identity:

    sha256:0da17b25695ea103e578d2678762297df9bc34a4c082ad7155490008da61ac6f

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

No alternate authority or input may be substituted.

## Frozen strategy and ledger authority

The exact strategy family, ledger identity, and order are:

    STRAT_G1_0001_V1
        sha256:e9f9985b2d2bcd8895ea2ae6a78a14eafd8c78f7fde0965c4a19591bd08942f3
    STRAT_G1_0013_V1
        sha256:88823b7f068cb3a7a500f66b026bbf709482dea32f5e4d23a1fb9ba85700628c
    STRAT_G1_0002_V1
        sha256:5ea839fda066d9b8116f2fe9f283325306d841b9f51e8d9a013df751c805ed5b
    STRAT_G1_0016_V1
        sha256:1914ec65262203981fab756fcb4a4102edc8ef2c46e3e00df798f60f9a353911
    STRAT_G1_0019_V1
        sha256:4012627caa347c74b5254e308b7ebcb99f0e617ea180f152f9fd06f4081e981e
    STRAT_G1_0024_V1
        sha256:27c5edfc8336cb55550d812d755156404fe9e074fcb02c42c96e9b6a263f7271
    STRAT_G1_0027_V1
        sha256:d979bece61f5c10d116b665eb367940df1d34439a6f06c8b8a0bfe70fb2c3aeb
    STRAT_G1_0023_V1
        sha256:0daad5d5e42ee818772b1cee9b2ce7e4b03286ced99aa252d3b576ffdc8a909d
    STRAT_G1_0022_V1
        sha256:20f034d347a6caf6050787b951c7fc6bf9982fac4fa08b61bd8a84c7a6b40e13

The only source directory is:

    results/strategy_research/phase_2b/
        e5376b7e3890bf3663910f5344f0f632857f0ccbfce650ff9efa906b507d8abc/
        trade_ledgers/

The complete source authority is exactly nine ledgers and 584,914 data rows.

Before replay, the launcher must verify each file's exact byte identity,
strategy order, per-ledger row count, and total row count. No missing or
additional file or row is allowed. Source rows remain in exact original CSV
order within the frozen strategy-major order. Timestamp sorting,
deduplication, filtering, merging, insertion, or repair is prohibited.

## Frozen numeric authority

For every source row, the only authorized equation is:

    atr_fraction =
        atr_at_signal / entry_price

    position_multiplier =
        Decimal("0.001") / atr_fraction

Every trade executes in an independent local Decimal context with:

    precision = 28
    rounding = ROUND_HALF_EVEN
    Emin = -999999
    Emax = 999999
    capitals = 1
    clamp = 0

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

All flags are cleared before every trade. Ambient Decimal context must not
affect computation. No quantization, clipping, cap, floor, alternative sizing
method, or scientific repair is authorized.

## Authorized production destination

The only authorized output path is:

    results/strategy_research/generation_2b/
        trade_level_sizing_replay.json

No timestamped or alternate final filename is authorized. The historical
`corrected_execution_result.json` must never be changed.

Destination semantics are write-once:

- absent destination permits first publication after every gate passes;
- exact byte-identical destination permits idempotent success without rewrite;
- differing existing bytes are a collision and must fail without overwrite;
- append, merge, truncation, replacement, and in-place repair are prohibited.

Publication must retain the atomic no-overwrite promotion, fsync, verification,
and temporary-file cleanup semantics frozen by the replay authority contract.

## Verify-before-evaluate gate

Before any trade-level replay arithmetic, the future launcher must verify:

1. branch and repository state are the authorized production state;
2. scientific replay code matches commit
   `f07f15abfe4c3fdd16134bbaeba893fca18cf5db`;
3. release orchestration matches the later invocation-authority commit;
4. this execution-release authority identity recomputes exactly;
5. replay authority identity recomputes exactly;
6. historical Generation-2B artifact bytes match the frozen SHA-256;
7. historical semantic and artifact identities are exact;
8. corrected execution manifest identity is exact;
9. Generation-2A normalized result identity is exact;
10. corrected Phase-2B batch result identity is exact;
11. sizing evaluator code identity is exact;
12. target risk is exactly `"0.001"`;
13. strategy family and order are exact;
14. all nine ledger byte identities and paths are exact;
15. per-ledger and total 584,914-row inventory is complete;
16. source row indexes and original order are complete and contiguous;
17. the complete Decimal-context authority is exact;
18. canonical destination is absent or eligible for byte-identical
    idempotency verification.

Failure of any check terminates before the first sizing computation.

## Authorized execution path

The launcher must use only this logical path:

    verified frozen ledgers
        -> deterministic source-row ingress
        -> replay_generation2b_trade_level_sizing
        -> Generation2BTradeLevelSizingReplayResult
        -> exact aggregate reconciliation
        -> semantic identity verification
        -> canonical in-memory serialization
        -> publish_generation2b_trade_level_sizing_replay
        -> canonical replay artifact

The launcher must not reconstruct a separate scientific result or bypass the
frozen replay or publication boundaries.

## Reconciliation gate

Before publication, all nine strategies must reconcile exactly against the
historical Generation-2B aggregate authority for:

    trade_count
    minimum_position_multiplier
    maximum_position_multiplier
    mean_position_multiplier
    median_position_multiplier
    minimum_atr_fraction
    maximum_atr_fraction
    mean_atr_fraction
    median_atr_fraction

No tolerance is authorized. Any mismatch blocks serialization and
publication.

Successful aggregate reconciliation proves compatibility with frozen
Generation-2B aggregate authority. It does not prove that replayed individual
values equal historically discarded transient values.

## Identity and verify-before-write gate

The semantic replay identity and publication bytes use exactly the preimage
and canonical JSON rules frozen by the replay authority contract. Semantic and
artifact byte identities remain distinct.

Before the first persistent filesystem mutation, the launcher and publisher
must verify entirely in memory:

1. all 584,914 source rows produced exactly one ordered replay trade;
2. all aggregate reconciliation gates passed;
3. semantic result identity recomputes exactly;
4. canonical serialization succeeds completely;
5. artifact byte identity is computed from exact serialized bytes;
6. no volatile runtime metadata entered either identity;
7. destination state satisfies write-once collision rules.

After first publication, read the exact destination bytes and verify:

- byte equality with canonical in-memory serialization;
- artifact byte identity recomputation;
- exact destination file SHA-256;
- semantic identity recomputation from the published canonical document;
- no leaked temporary or alternate files.

## Failure stages

The execution record must distinguish these failure stages:

1. `CODE_AUTHORITY_FAILURE`;
2. `UPSTREAM_AUTHORITY_FAILURE`;
3. `LEDGER_AUTHORITY_FAILURE`;
4. `INPUT_COMPLETENESS_FAILURE`;
5. `NUMERIC_CONTEXT_FAILURE`;
6. `TRADE_REPLAY_FAILURE`;
7. `AGGREGATE_RECONCILIATION_FAILURE`;
8. `SEMANTIC_IDENTITY_FAILURE`;
9. `SERIALIZATION_FAILURE`;
10. `COLLISION_FAILURE`;
11. `FILESYSTEM_PUBLICATION_FAILURE`.

Failure never authorizes scientific adaptation. A failed attempt must not
modify the historical G2B artifact or any source ledger. Before publication,
it must leave no persistent replay output. Publication failure must preserve
any pre-existing destination and clean safe temporary state.

## No adaptation and retry semantics

After authorized replay begins, the following are prohibited:

- changing Decimal precision, rounding, traps, or flag-clearing scope;
- modifying target risk or sizing formula;
- dropping invalid, inconvenient, or unfavorable rows;
- removing or reordering strategies or ledgers;
- timestamp sorting;
- deduplicating or changing source row indexes;
- price, ATR, timestamp, or provenance repair;
- replaying with an alternate sizing method;
- result-dependent retry with changed scientific inputs;
- overwriting the historical Generation-2B artifact;
- using replay or Generation-2C output to adapt replay authority.

A technical retry is permitted only when code authority, scientific authority,
all inputs, ordering, numeric context, and destination semantics are unchanged,
and no result-dependent adaptation occurred.

## Single production execution semantics

This release authorizes exactly one scientific replay specification. It does
not authorize parameter grids, alternative contexts, result-dependent reruns,
or comparison of replay variants.

An idempotent invocation against exact byte-identical output is a technical
verification, not a second scientific execution. A collision is a failure and
does not authorize overwrite or adaptation.

## Execution record requirement

After a future successful production replay, create a separate immutable
execution record containing observed facts only:

- execution-release scientific authority identity;
- later invocation authority identity;
- scientific replay implementation commit;
- release-orchestration implementation commit;
- replay authority identity;
- every historical G2B and upstream identity in this contract;
- historical G2B file SHA-256;
- all nine ordered ledger identities and row counts;
- total row count;
- complete Decimal-context authority and target risk;
- replay semantic result identity;
- replay artifact byte identity;
- canonical output path and exact output file SHA-256;
- complete reconciliation status;
- focused and regression test results;
- controlled repository and filesystem state.

Observed replay identities and output hashes must not be invented or frozen
before execution.

## Downstream Generation-2C boundary

Successful replay publication does not itself unblock Generation-2C.

After replay publication, a separate Generation-2C ingress authority contract
must bind the exact replay artifact semantic and byte identities and define
deterministic translation from replay trades into `ExposureTrade` values.
Generation-2C must consume preserved `position_multiplier` strings from the
replay artifact and must never recompute sizing.

Until that ingress authority is committed and implemented, the Generation-2C
production artifact must remain absent.

## Next implementation gate

After this contract is committed, the only authorized next milestone is:

    GENERATION-2B TRADE-LEVEL SIZING REPLAY
    EXECUTION-RELEASE RED PHASE

That phase may freeze tests for the release launcher and execution record
surface. It may not execute the production replay or create the replay
artifact.
