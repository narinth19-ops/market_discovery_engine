# Layered Semantic Authority Model

Status: **RECOMMENDED_PENDING_GOVERNANCE**

## Layers

```text
Layer 1 — ADR-0004 Family Membership Authority
    -> Layer 2 — Candidate Canonical Identifier Authority
        -> Layer 3 — Candidate Predicate / Observation-Selection Authority
            -> Layer 4 — Candidate Direction Authority
                -> Layer 5 — Confirmation Outcome / Estimand Mapping
```

Layers 1–2 are scientifically resolved at the evidence level. Layer 3 is
blocked by feature semantics. Layer 4 has full historical provenance but needs
an operative scientific decision. Layer 5 remains entirely open here.

## Identity ownership

Each layer should have a separate immutable identity because ownership and
freeze timing differ:

- family membership: ADR-0004 and content-identified S04 view;
- canonical identifier: grammar and canonical name;
- predicate authority: feature/selection scientific contract;
- direction: dedicated historical-direction authority;
- outcome/estimand: statistical contract.

Facts must never be added by mutating an earlier identity. A downstream lineage
carrier should compose the required prior identities explicitly and verify each
before use.

## Mapping counts

| mapping | exact | ambiguous | missing |
|---|---:|---:|---:|
| canonical member → predicate token set | 374/374 | 0/374 | 0/374 |
| canonical member → historical direction | 374/374 | 0/374 | 0/374 |

The first count proves syntax mapping, not complete observation-selection
semantics. The second proves historical direction, not permission to use it in
confirmation.

## Scientific materiality

| fact | classification | initial safe layer |
|---|---|---|
| canonical candidate identifier | FROZEN_HISTORICAL_AUTHORITY | Layer 2 |
| predicate key set | FROZEN_HISTORICAL_AUTHORITY | Layer 2 as syntax |
| predicate values | FROZEN_HISTORICAL_AUTHORITY | Layer 2 as syntax |
| predicate grammar | RECONSTRUCTED_DESCRIPTIVE_FACT; normative use pending governance | Layer 2 contract |
| upstream feature semantics | REQUIRES_FORMAL_CONFIRMATION_DECISION | Layer 3 |
| candidate direction | RECONSTRUCTED_DESCRIPTIVE_FACT and REQUIRES_FORMAL_CONFIRMATION_DECISION for use | Layer 4 |
| outcome generator | REQUIRES_FORMAL_CONFIRMATION_DECISION | Layer 5 |
| outcome horizon | PROHIBITED_TO_INFER | Layer 5 after approval |
| estimand | PROHIBITED_TO_INFER | Layer 5 after approval |
| monthly aggregation | PROHIBITED_TO_INFER | later statistical layer |
| serialization path/class name | IMPLEMENTATION_DETAIL | none unless deterministic identity contract requires it |

No byte-level SHA preimage is approved by this conceptual model.
