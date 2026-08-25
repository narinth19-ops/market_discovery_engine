# Generation-2B Trade-Level Sizing Replay Authority Contract

Status: `FROZEN — REPLAY NOT YET IMPLEMENTED OR EXECUTED`

## Purpose and authority boundary

This contract authorizes one additive, deterministic replay of the already
frozen Generation-2B sizing equation over the already frozen corrected
Phase-2B trade ledgers.

The replay will create new immutable trade-level sizing evidence for later
Generation-2C ingress. It does not recover historical trade-level
`position_multiplier` values. Those historical transient values were not
preserved, and their exact Decimal runtime context cannot be proven.

The future replay result must therefore be described only as:

    newly authorized deterministic replay evidence

It must not be described as recovered historical trade-level evidence.

This contract does not implement or execute the replay. It does not authorize
Generation-2C execution. It does not modify or replace any existing
Generation-2B artifact.

## Replay authority identity

The frozen replay scientific authority identity is:

    sha256:0da17b25695ea103e578d2678762297df9bc34a4c082ad7155490008da61ac6f

It is the SHA-256 of the UTF-8 JSON serialization of the authority preimage
defined below, using sorted keys, compact separators, and no trailing newline:

    json.dumps(
        authority_preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

The authority preimage contains exactly:

- `authority_version = 1`;
- `authority_type = "generation2b_trade_level_sizing_replay"`;
- the frozen upstream identities and hashes in this contract;
- the exact ordered strategy and ledger authorities;
- `target_risk_fraction = "0.001"`;
- the two frozen formula strings in this contract;
- the complete frozen Decimal context in this contract;
- `ordering = "frozen_strategy_order_then_source_csv_row_order"`;
- the canonical destination in this contract.

The authority identity does not include itself. The future implementation must
materialize this preimage directly and verify the frozen identity before
evaluating any trade.

## Code authority separation

The scientific equation is bound to the frozen Generation-2B sizing evaluator
identity below. Replay orchestration, materialization, and publication code do
not yet exist, so this contract cannot truthfully freeze their final git
commit.

The replay artifact must contain `authorized_code_commit`. A later execution
release contract, committed after the implementation is GREEN, must freeze its
exact value and authorize execution. Until that release exists, no replay may
run and no replay artifact may be created.

## Frozen upstream authorities

Corrected Generation-2B execution manifest identity:

    sha256:d9b48ce549102049cace185852ae1a926c0eb604b92d40854bdb76c9888a3cfc

Generation-2A normalized result identity:

    sha256:6f3fe56780e5b203bf7bc7034561859d961bede85a342ce871b38a6cbf4517e9

Corrected Phase-2B batch result identity:

    sha256:c4f72c963e320bc6a5e4c0c910519d53af61667a315705fe19019ed700fb8ed0

Generation-2B sizing evaluator code identity:

    sha256:a6fd8d72e6a286064349ada84fee0fe571cd5e60dfe149f35caa3511eef33a5b

Frozen Generation-2B semantic result identity:

    sha256:4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393

Frozen Generation-2B artifact byte identity:

    sha256:2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

Frozen Generation-2B artifact file SHA-256:

    2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

Frozen Generation-2B artifact path:

    results/strategy_research/generation_2b/
        corrected_execution_result.json

Frozen target risk:

    Decimal("0.001")

No alternate artifact, semantic authority, target risk, or source ledger may
be substituted.

## Frozen strategy and ledger authorities

The replay must use exactly this family, ledger identity, and order:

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

The source directory is exactly:

    results/strategy_research/phase_2b/
        e5376b7e3890bf3663910f5344f0f632857f0ccbfce650ff9efa906b507d8abc/
        trade_ledgers/

The inventory contains nine ledgers and 584,914 rows. Every ledger must be
non-empty and must match its exact byte identity before any sizing evaluation.

No strategy may be added, removed, reordered, filtered, ranked, or replaced.

## Scientific replay equation

For each source row, replay exactly:

    atr_fraction =
        atr_at_signal / entry_price

    position_multiplier =
        Decimal("0.001") / atr_fraction

`entry_price` and `atr_at_signal` must be constructed directly from their CSV
text with `Decimal(value)`. Both must be finite and strictly positive.

No alternate equation, cap, floor, quantization, portfolio input, account or
capital input, broker-margin input, or strategy-specific override is allowed.
No timestamp participates in the multiplier equation. No row may be skipped
because of its computed or downstream result.

The existing Generation-2B binary64 reconciliation remains diagnostic. It must
be replayed to preserve existing rejection behavior, but it must not replace
the Decimal multiplier authority or enter the replay semantic identity unless
a later implementation contract explicitly freezes such a field. The
canonical trade fields below are sufficient for this replay authority.

## Frozen Decimal context

Replay must execute inside a newly constructed local `decimal.Context` with
exactly these values:

    precision = 28
    rounding = ROUND_HALF_EVEN
    Emin = -999999
    Emax = 999999
    capitals = 1
    clamp = 0

Trap settings are exactly:

    InvalidOperation = True
    DivisionByZero = True
    Overflow = True
    Underflow = False
    Subnormal = False
    Inexact = False
    Rounded = False
    Clamped = False
    FloatOperation = False

All flags must be cleared before every trade. Each trade must be evaluated in
an independent local context with those values. Flags raised by one trade must
not affect any later trade. No ambient process Decimal state may be read or
relied upon.

These values reproduce the runtime evidence observed during authority design,
while converting previously implicit process state into explicit new replay
authority. Python patch version and the concrete C or Python Decimal
implementation are not semantic inputs once operands, operations, complete
context, and Decimal-to-string rules are explicit. An implementation must
conform to Python's `decimal` arithmetic semantics and prove identical
contract test vectors. Any implementation difference is a replay failure, not
authority to change expected values.

No explicit quantization occurs. Rounding inherent in division under the
frozen context is authoritative.

## Replay input boundary

For every source row the replay must preserve:

    strategy_id
    source_ledger_identity
    source_row_index
    signal_timestamp
    entry_timestamp
    exit_timestamp
    entry_price
    atr_at_signal

`source_row_index` is zero-based among data rows, excluding the CSV header. It
binds output to exact ledger byte order.

No row may be deduplicated, reordered by timestamp, filtered, synthesized,
repaired, merged, or removed. Identical rows remain distinct when their source
row indexes differ. Missing, malformed, non-finite, or unauthorized input must
fail the replay; it must never be inferred or repaired.

## Canonical replay artifact schema

The top-level document contains exactly:

    contract_version
    replay_authority_identity
    authorized_code_commit
    generation2b_execution_manifest_identity
    generation2a_normalized_result_identity
    generation2b_phase2b_batch_result_identity
    generation2b_sizing_evaluator_code_identity
    generation2b_semantic_result_identity
    generation2b_artifact_identity
    generation2b_artifact_sha256
    target_risk_fraction
    decimal_context
    strategy_hypothesis_ids
    ledger_identities
    trade_count
    trades
    semantic_result_identity

`contract_version` is integer `1`.

`replay_authority_identity` equals the frozen authority identity in this
contract. `authorized_code_commit` is the exact lowercase 40-character git
commit frozen later by the replay execution release.

`decimal_context` contains exactly the context and trap fields frozen above,
including `flags_clear_scope = "before_each_trade"`.

Each item in `ledger_identities` contains exactly:

    strategy_id
    ledger_identity

Each item in `trades` contains exactly:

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

The price, ATR, and ATR fraction are included because they are scientifically
required to audit each multiplier without guessing its primitive input or row
correspondence. No return, outcome, classification, exposure, portfolio, or
other analytic field belongs in this artifact.

## Canonical ordering

Top-level `strategy_hypothesis_ids` and `ledger_identities` use the frozen
nine-strategy order.

`trades` is strategy-major in that same order. Within each strategy, trades
use exact ascending `source_row_index`, which is exact original CSV row order.

The artifact must not sort by timestamp, multiplier, price, ATR, result, or any
other value. It must not deduplicate identical content.

## Canonical scalar representation

Timestamps must equal the source CSV strings byte-for-character and must also
parse under `datetime.fromisoformat` to naive, minute-aligned datetimes with
`signal_timestamp < entry_timestamp <= exit_timestamp`. No timezone,
sub-minute component, normalization, or repair is allowed.

Decimal fields are strings produced by `str(Decimal)` from the exact parsed or
computed Decimal under the frozen context. They must be finite. No trailing
zero normalization, fixed-width formatting, exponent rewriting, or
quantization is allowed beyond `str(Decimal)`.

Integer fields are JSON integers, never strings, floats, or booleans.

## Canonical serialization

The exact publication bytes are:

    json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8") + b"\n"

No wall-clock timestamp, hostname, username, process identifier, temporary
path, working directory, random identifier, object representation, or other
volatile metadata may enter semantic or artifact identity.

## Identity model

The replay authority identity binds the frozen scientific authorization and
is distinct from any observed replay result.

The semantic replay result identity is:

    "sha256:" + sha256(semantic_preimage_bytes).hexdigest()

The semantic preimage is the canonical JSON serialization, without a trailing
newline, of every top-level artifact field except
`semantic_result_identity`. It therefore binds every trade and every
scientifically meaningful provenance field, including the execution commit.
It does not include itself.

The artifact byte identity is:

    "sha256:" + sha256(serialized_artifact_bytes).hexdigest()

It is computed over the exact final publication bytes including the final
newline. The replay authority identity, semantic result identity, and artifact
byte identity are distinct and may never substitute for one another.

## Reconciliation against frozen Generation-2B

Before publication, recompute and compare these exact per-strategy fields to
the frozen canonical Generation-2B result:

    trade_count
    minimum_position_multiplier
    maximum_position_multiplier
    mean_position_multiplier
    median_position_multiplier
    minimum_atr_fraction
    maximum_atr_fraction
    mean_atr_fraction
    median_atr_fraction

Mean and median use the existing Generation-2B batch evaluator semantics and
the frozen Decimal context. Every decimal comparison is exact; no tolerance is
authorized.

All nine strategies must reconcile. Any failure blocks serialization and
publication.

Successful reconciliation proves compatibility with the frozen Generation-2B
aggregate authority. It does not prove that any replayed individual
multiplier equals an unpreserved historical transient value.

## Verify-before-compute rule

Before evaluating even one trade, future replay invocation must verify:

1. repository HEAD equals the code commit authorized by the later execution
   release;
2. the working tree contains no unauthorized relevant changes;
3. replay authority identity recomputes exactly;
4. frozen Generation-2B artifact bytes and file SHA-256 are exact;
5. every frozen upstream semantic and artifact identity is exact;
6. all nine source ledger byte identities are exact;
7. strategy family and order are exact;
8. target risk is exactly `Decimal("0.001")`;
9. the complete Decimal context specification is exact;
10. the ledger inventory is complete, contains exactly nine files, and every
    ledger is non-empty;
11. the canonical destination is absent or eligible for later byte-identical
    idempotency verification.

Failure terminates replay before sizing evaluation.

## Verify-before-write rule

Before the first persistent filesystem mutation, future publication must
verify entirely in memory:

1. replay completed for every source row;
2. each output row maps one-to-one to its source ledger and row index;
3. total trade count is exactly 584,914 and per-strategy counts match the
   frozen ledger inventory;
4. complete aggregate reconciliation passed for all nine strategies;
5. semantic identity recomputes exactly;
6. canonical serialization succeeds completely;
7. output path is the canonical destination;
8. no temporary, partial, alternate, or result-dependent artifact is needed.

No destination directory or result file may be created before those checks
complete.

## Canonical publication destination

The only authorized replay artifact destination is:

    results/strategy_research/generation_2b/
        trade_level_sizing_replay.json

The replay must never overwrite, rename, or modify:

    results/strategy_research/generation_2b/
        corrected_execution_result.json

No timestamped or alternate replay filename is authorized.

## Collision and idempotency

Publication is write-once:

- absent destination permits first atomic publication;
- exact byte equality permits idempotent success without rewriting;
- differing existing bytes are an explicit collision and must fail;
- overwrite, append, merge, truncation, and in-place repair are prohibited.

Publication must use an atomic no-overwrite promotion and fsync behavior
consistent with the existing Generation-2C publication boundary. Temporary
files must be removed after success or failure without altering any existing
destination.

## Prohibited adaptations

The replay prohibits:

- sizing formula, precision, rounding, context, or target-risk changes;
- row or strategy exclusion;
- row insertion, merging, or deduplication;
- timestamp, price, or ATR repair;
- multiplier clipping, caps, floors, or extra quantization;
- alternative ordering;
- portfolio optimization, leverage recommendation, or capital allocation;
- broker margin modeling;
- result-dependent reruns or parameter changes;
- using Generation-2C output to change replay evidence;
- recomputing sizing inside Generation-2C.

A technical retry is permitted only when authority and inputs are unchanged,
no result-dependent adaptation occurred, and any existing destination is
absent or byte-identical.

## Downstream Generation-2C boundary

Generation-2C remains scientifically blocked. This contract alone does not
authorize its input ingress or production execution.

Generation-2C may be reconsidered only after:

1. replay RED tests and implementation are committed;
2. a separate replay execution release freezes the final code commit;
3. one authorized replay successfully publishes the immutable artifact;
4. replay semantic and byte identities are independently verified and
   recorded;
5. a separate Generation-2C ingress authority binds that exact artifact.

Until all five conditions hold, the Generation-2C production destination must
remain absent.
