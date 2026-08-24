# D37 Phase 0.1 — Mandatory design manifest contract

Status: **CLOSED**

The authoritative machine-readable manifest is
`research.statistics.d37_validation.mandatory_design_manifest.MANDATORY_DESIGNS`.
It materializes an immutable, canonically ordered tuple of declarative rows; no
row stores a callback or executable generator.

Each row binds:

- design and protocol IDs;
- DGP family, parameter-set ID and exact parameters;
- support family, exact support parameters and supported-month count;
- dependence model and parameters;
- heteroskedasticity and seasonality models;
- zero conditional-mean null target;
- 36-month calendar length;
- mandatory status and frozen replication rule; and
- canonical SHA-256 identity over all scientifically material row facts.

Identity excludes shard count, execution order, machine identity, simulation
results, rejection counts and p-values. The manifest is sorted by canonical
`design_id`; identity replay and absence of duplicate scientific rows are
contract-tested.

Constants materialized with the manifest:

```text
protocol_version = ADR0005_D37_V1
calendar_length = 36
Holm thresholds = 374
minimum replications per design = 74,800,000
```
