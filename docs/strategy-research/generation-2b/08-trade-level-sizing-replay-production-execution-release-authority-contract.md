# Generation-2B Trade-Level Sizing Replay Production Execution Release Authority Contract

Status: `FROZEN — PRODUCTION REPLAY NOT YET EXECUTED`

## Purpose

This contract freezes the final authority for one later production execution
of the additive Generation-2B trade-level sizing replay. It binds the frozen
scientific replay, execution-release orchestration, and production invocation
implementations without changing their distinct meanings.

This milestone does not execute the 584,914-row replay, publish its artifact,
or authorize Generation-2C.

The future output is newly authorized deterministic replay evidence. It is not
recovered historical per-trade evidence, and it does not replace or redefine
the historical Generation-2B result.

## Production execution release authority identity

The frozen production execution release authority identity is:

    sha256:84dad531c3277f2ecd480acaf69a2247bf372316d1cbf2c8086f9884bbdb1927

It is the SHA-256 of the UTF-8 canonical JSON serialization of the release
preimage, using sorted keys, compact separators, and no trailing newline:

    json.dumps(
        release_preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

The release preimage contains exactly these keys and the values frozen in this
contract:

    authority_type
    decimal_context_authority
    execution_release_commit
    execution_release_scientific_authority_identity
    execution_semantics
    generation2b_artifact_identity
    generation2b_artifact_sha256
    generation2b_semantic_result_identity
    ledger_identities
    per_ledger_row_counts
    production_destination
    production_invocation_authority_identity
    production_invocation_commit
    release_version
    replay_authority_identity
    scientific_replay_commit
    source_row_count
    strategy_hypothesis_ids
    target_risk_fraction

The fixed scalar values are:

    release_version = 1
    authority_type =
        "generation2b_trade_level_sizing_replay_production_execution_release"
    execution_semantics = "one_authorized_production_replay"

Tuple authorities are represented as JSON arrays, including nested trap,
ledger-identity, and per-ledger-row-count pairs. The identity excludes itself
and all replay result values observable only after execution.

## Bound implementation authority

The three exact implementation checkpoints are:

1. Scientific replay implementation:

       scientific_replay_commit =
           f07f15abfe4c3fdd16134bbaeba893fca18cf5db

2. Execution-release orchestration:

       execution_release_commit =
           4ad32ae74be63b0b5c6bacd1f327a4da7f0e1a15

3. Production invocation implementation:

       production_invocation_commit =
           fb2e52a3d5b2b1df8f6b811e4dc06b58316c3085

No documentation commit, runtime HEAD, or generic current-code identity may
replace any of these checkpoints. Production execution from different code
must fail before scientific evaluation.

## Bound scientific authorities

Replay authority identity:

    sha256:0da17b25695ea103e578d2678762297df9bc34a4c082ad7155490008da61ac6f

Execution-release scientific authority identity:

    sha256:5295da97f54d18f8d9fdc648d6bfcc57b6a6ddc0a207781617612b632a685e81

Production invocation authority identity:

    sha256:42e5d8c82e6c76fffee38dfb632fef903caac05d6cd1005206cd33e6f1e3fada

Historical Generation-2B semantic result identity:

    sha256:4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393

Historical Generation-2B artifact identity:

    sha256:2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

Historical Generation-2B file SHA-256:

    2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

Historical artifact path:

    results/strategy_research/generation_2b/
        corrected_execution_result.json

Target risk and total source-row authority remain:

    target_risk_fraction = "0.001"
    source_row_count = 584914

No authority in this section may be inferred, substituted, or adapted after
observing replay output.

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

The sum is exactly 584,914 rows. Source rows retain exact original CSV order,
zero-based source-row indexes, and frozen strategy-major order. Adding,
omitting, replacing, sorting, deduplicating, filtering, merging, repairing, or
synthesizing a ledger or row is prohibited.

## Decimal execution authority

Every calculation uses the existing replay boundary with exactly:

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

Ambient Decimal state must not affect the replay. The invocation and release
layers may verify this authority but may not reimplement or alter arithmetic.

## Only authorized execution path

The only permitted production path is:

    frozen nine ledger authorities
        -> generation2b_trade_level_sizing_replay
        -> generation2b_trade_level_sizing_replay_execution_release
        -> generation2b_trade_level_sizing_replay_production_invocation
        -> canonical replay artifact

No alternate launcher, low-level sizing-evaluator call, independent replay,
serialization, hashing, or publication path is authorized.

## Canonical destination and collision authority

The only destination is:

    results/strategy_research/generation_2b/
        trade_level_sizing_replay.json

Before first execution the destination must be absent. If exact canonical
bytes already exist, an idempotent retry may succeed without replacement. If
existing bytes differ, execution must fail as a collision without overwrite,
append, merge, truncation, repair, or alternate destination.

## Verify before evaluation

Before the first scientific replay calculation, execution must verify:

1. repository execution state and all three implementation commits;
2. production execution, replay, execution-release, and invocation authority
   identities;
3. historical Generation-2B semantic, artifact, and file-byte identities;
4. all nine ordered ledger byte identities and exact file inventory;
5. every per-ledger row count and total 584,914-row count;
6. strategy family, strategy-major order, source-row indexes, and row order;
7. target risk exactly `"0.001"`;
8. complete Decimal context and trap authority;
9. canonical destination precondition and collision policy;
10. absence of unauthorized production-relevant working-tree changes.

Any mismatch terminates before scientific replay.

## Verify before write

Before the first persistent filesystem mutation, execution must verify:

1. replay completed through the only authorized path;
2. exactly 584,914 rows and all nine strategies were processed in order;
3. every per-strategy source-row order remained exact;
4. all aggregate reconciliation required by the replay contract passed;
5. replay semantic identity is valid and recomputes exactly;
6. canonical serialization completed entirely in memory;
7. artifact byte identity was computed from the exact serialized bytes;
8. destination state satisfies absence, idempotency, and collision authority.

Publication must be atomic. No partial, temporary, or alternate artifact may
remain after success or failure.

## One-time execution and retry semantics

This contract authorizes exactly one frozen scientific replay specification.
It does not authorize parameter searches, output-dependent changes, or an
adaptive rerun.

A technical retry is permitted only when all scientific and code authorities,
input bytes, row ordering, Decimal semantics, target risk, and strategy family
are unchanged, and the canonical destination is absent or byte-identical.

## Required execution record

After a future successful production execution, create a separate immutable
record containing observed facts at minimum:

- production execution release authority identity;
- all three implementation commits;
- replay, execution-release, and invocation authority identities;
- historical Generation-2B semantic, artifact, and file identities;
- ordered ledger identities and exact per-ledger and total row counts;
- target risk and complete Decimal context authority;
- observed replay semantic identity;
- observed replay artifact byte identity and exact output file SHA-256;
- canonical output path;
- reconciliation result;
- published or byte-identical idempotent disposition.

The future replay semantic and artifact identities must not be predeclared.

## Failure record

Failed execution must record an explicit terminal classification, including as
applicable:

- `CODE_AUTHORITY_FAILURE`;
- `UPSTREAM_BYTE_AUTHORITY_FAILURE`;
- `LEDGER_IDENTITY_FAILURE`;
- `ROW_COUNT_FAILURE`;
- `DECIMAL_CONTEXT_FAILURE`;
- `REPLAY_EVALUATION_FAILURE`;
- `RECONCILIATION_FAILURE`;
- `SERIALIZATION_FAILURE`;
- `COLLISION_FAILURE`;
- `PUBLICATION_FAILURE`.

Failure does not authorize changing the replay specification or any frozen
input or code authority.

## Generation-2C boundary

This contract does not authorize Generation-2C execution and does not modify
the existing Generation-2C blocker. After successful replay publication, a
separate ingress authority must bind the observed replay semantic and artifact
identities before Generation-2C may consume preserved multipliers.

## Execution gate

The real production replay remains prohibited until:

1. this contract is committed and the working tree is clean;
2. the committed contract identity recomputes exactly;
3. all implementation and scientific authorities verify exactly;
4. focused and regression tests are GREEN;
5. historical Generation-2B authority remains byte-identical;
6. the replay destination is absent before first publication;
7. the next milestone explicitly invokes the authorized one-time execution.

This contract milestone itself must not execute or publish the replay.

## Next milestone

After this contract is committed, the only authorized next milestone is:

    GENERATION-2B TRADE-LEVEL SIZING REPLAY
    AUTHORIZED ONE-TIME PRODUCTION EXECUTION
