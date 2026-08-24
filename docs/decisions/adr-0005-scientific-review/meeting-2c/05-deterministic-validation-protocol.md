# Deterministic validation protocol

Full D37 execution begins only from a committed immutable manifest containing:

- protocol version and namespace;
- every mandatory and robustness-only design ID;
- exact DGP and support parameters;
- supported count and calendar positions/rule;
- replication count and shard inventory;
- reference-law evaluator identity; and
- acceptance-rule identity.

Each validation shard derives its random stream from the logical preimage

```text
namespace = "ADR0005_D37_NULL_CALIBRATION_V1"
protocol_identity
synthetic_design_identity
replication_shard_identity
```

through the later canonical identity/seed encoding. No future input, candidate
outcome, observed p-value, execution ordering or previous calibration result
enters the seed. Shards are non-overlapping and deterministic. Re-execution of
the same manifest reproduces the same streams and counts.

Validation seeds are not D13 production seeds: D13 remains not applicable to
the non-resampling primary inference.

The runner records per-cell rejection counts, exact confidence bounds,
numerical-reference bounds, failures and complete lineage. Results from every
mandatory design are published together; selective disclosure is prohibited.
