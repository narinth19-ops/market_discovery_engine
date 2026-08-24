# D37 Level 1 — execution contract

Status: **FROZEN BEFORE DIAGNOSTIC EXECUTION**

Level 1 uses only the ten sentinel IDs already frozen in the mandatory design
manifest. No sentinel may be added, removed or replaced after results exist.

## Fixed execution

```text
replications per sentinel = 1,000,000
sentinels = 10
total vectors = 10,000,000
calendar length = 36
deterministic shards per sentinel = 10
```

The fixed diagnostic tails are:

```text
0.05, 0.01, 0.005, 0.001, 0.05/100, 0.05/200, 0.05/374
```

One million replications gives about 134 expected events at the smallest tail.
It can detect gross inflation but cannot satisfy the Level-2 replication or
simultaneous acceptance rule.

## Conservative decision equivalence

For a continuous decreasing survival law and certified critical interval
`q_u in [q_L,q_U]`, `SN > q_U` proves `p<u`. Equality or a statistic in the
critical uncertainty band is not rejected. This is conservative relative to
the frozen `p<=u` rule and cannot create favorable false rejections.

## Diagnostic classification

There are `10*7=70` predeclared cells. Each cell receives a two-sided exact
Clopper–Pearson interval with family error `0.01`, allocated equally across the
70 cells. The preregistered gross-inflation ceiling is `1.50*u`:

- `CLEAR_PASS`: interval upper bound `<=1.50*u`;
- `CLEAR_FAIL`: interval lower bound `>1.50*u`;
- `INCONCLUSIVE`: otherwise.

The 50% ceiling is deliberately a gross-defect screen, not D37 acceptance.
Any `CLEAR_FAIL` blocks automatic progression. All-pass means only
`LEVEL1_NO_EARLY_INVALIDITY_DETECTED`; inconclusive cells yield
`LEVEL1_INCONCLUSIVE`.

## Streaming and evidence

Each design uses deterministic validation-only shard streams, chunked 36-month
generation and integer aggregation. Raw paths are not retained. Results bind
protocol, design identity, runner/reference-law versions, backend identity,
replication count, valid/non-evaluable counts and per-tail counters.

Every path uses the frozen support lattice and self-normalized statistic.
Critical intervals are computed by the certified reference-law evaluator once
per tail; no per-path numerical approximation or reference-law shortcut is
permitted.

This execution accesses no candidate outcome or future confirmation input and
cannot satisfy D37 scientific acceptance.
