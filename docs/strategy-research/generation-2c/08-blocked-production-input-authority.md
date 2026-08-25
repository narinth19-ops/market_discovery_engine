# Generation-2C Blocked Production Input Authority

Status: `BLOCKED — PRODUCTION EXECUTION NOT AUTHORIZED`

## Decision

Generation-2C production execution is blocked because the frozen evidence does
not preserve an authoritative trade-level `position_multiplier` for every
trade.

The production `ExposureTrade` boundary requires, for every trade:

    strategy_id
    signal_timestamp
    entry_timestamp
    exit_timestamp
    position_multiplier

The first four values are present directly in the frozen corrected Phase-2B
trade ledgers. The fifth value is not present in those ledgers or in the
canonical Generation-2B result at trade level.

No Generation-2C production artifact was created during this audit.

## Frozen authority checked

The canonical Generation-2B artifact checked was:

    results/strategy_research/generation_2b/
        corrected_execution_result.json

Its observed file SHA-256 was:

    2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

This equals the frozen artifact byte authority:

    sha256:2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

The artifact declares the frozen semantic authority:

    sha256:4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393

The corrected immutable Phase-2B ledger directory checked was:

    results/strategy_research/phase_2b/
        e5376b7e3890bf3663910f5344f0f632857f0ccbfce650ff9efa906b507d8abc/
        trade_ledgers/

The exact ledger authorities bound by the canonical Generation-2B artifact
were checked in frozen family order:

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

Every observed ledger digest matched the identity recorded in the canonical
Generation-2B artifact.

## Trade-level evidence present

The corrected ledgers preserve these required values directly on every row:

- `strategy_hypothesis_id`, which can supply `strategy_id` without changing
  identity;
- `signal_timestamp`;
- `entry_timestamp`;
- `exit_timestamp`.

All nine frozen strategies are represented. The checked ledgers contain
584,914 rows in total:

    STRAT_G1_0001_V1     59,448
    STRAT_G1_0013_V1     82,522
    STRAT_G1_0002_V1     29,376
    STRAT_G1_0016_V1     64,972
    STRAT_G1_0019_V1     55,933
    STRAT_G1_0024_V1     18,403
    STRAT_G1_0027_V1     87,177
    STRAT_G1_0023_V1     75,985
    STRAT_G1_0022_V1    111,098

No duplicate was observed for the checked tuple of strategy identity, signal
timestamp, entry timestamp, and exit timestamp.

The ledgers also preserve `entry_price` and `atr_at_signal`, but they do not
contain a `position_multiplier` field.

## Missing authority

The exact unavailable field is:

    position_multiplier for each individual trade

The frozen Generation-2B sizing implementation computes each multiplier as:

    target_risk_fraction / (atr_at_signal / entry_price)

The batch evaluator retains those computed values only long enough to derive
per-strategy aggregate statistics. The materialized canonical Generation-2B
result preserves only:

    minimum_position_multiplier
    maximum_position_multiplier
    mean_position_multiplier
    median_position_multiplier

It does not preserve the ordered trade-level multiplier sequence or a
trade-level sized ledger identity.

## Why the aggregate result is insufficient

Per-strategy minimum, maximum, mean, and median values cannot identify the
multiplier assigned to each timestamped trade. Many distinct trade-level
sequences can have the same aggregate statistics.

The canonical Generation-2B result therefore proves aggregate sizing outcomes
but cannot directly supply the complete `ExposureTrade` tuple required by
Generation-2C.

Re-evaluating the frozen formula over `entry_price` and `atr_at_signal` would
create a new set of trade-level computed values. Although that computation is
deterministic under the present implementation, its outputs are not an
already preserved trade-level artifact. Treating recomputed values as if they
were frozen observed evidence would exceed deterministic representation
translation and violate the no-inference/no-repair production-input rule.

The alternate Phase-2B ledger directory
`85cdea51b5166ddd9fd250aa31b563ed6e87084fccc47cea6b51e770d9ac1efe`
was also checked. It does not contain a trade-level `position_multiplier`, is
not the complete nine-strategy corrected ledger authority bound by the
canonical Generation-2B result, and cannot substitute for that authority.

## Required upstream closure

Production input authority can be reopened only by one of these explicit
scientific authority actions:

1. Provide a canonical, immutable Generation-2B trade-level sized artifact
   that preserves for every frozen ledger row:
   strategy identity, signal timestamp, entry timestamp, exit timestamp, and
   exact `position_multiplier`; bind its schema, deterministic ordering,
   complete nine-strategy coverage, source ledger identities, semantic
   identity, and exact file hash.

2. Freeze a new upstream recomputation authority that explicitly authorizes
   deriving each trade-level multiplier from the already frozen ledger bytes,
   target risk, Decimal interpretation, and exact sizing implementation; then
   publish and independently verify the resulting immutable trade-level sized
   artifact before Generation-2C ingress is authorized.

Either closure must define duplicate handling, missing-data failure, exact
timestamp parsing, Decimal semantics, canonical serialization, provenance,
and collision behavior. It must not use Generation-2C results to alter any
input.

Until one of those boundaries is committed and its artifact exists under
verified authority:

- no Generation-2C production input ingress may synthesize multipliers;
- no production runner invocation is authorized;
- no Generation-2C production publication is authorized;
- `results/strategy_research/generation_2c/portfolio_feasibility_result.json`
  must remain absent.
