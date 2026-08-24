# Candidate Identity Domain Analysis

## Domain H — historical candidate domain

The historical scientific family is represented by canonical candidate names
of the form `dimension=value__...`. The committed ADR-0004 identifies the
intended family as all 374 raw canonical candidates that were BH-significant in
the frozen Generation 1 exploratory family.

Known historical identifiers and carriers are:

| identifier/carrier | content | status |
|---|---|---|
| canonical candidate name | ordered feature/value predicates | authoritative family description through ADR-0004; historical bytes live in ignored results artifacts |
| S04 selected row | canonical name plus Generation 1 validation fields | immutable historical evidence, content-identified by later preregistration |
| focused manifest row | canonical name and historical depth metadata | historical candidate-construction evidence |
| predicate mapping | parsed dimension/value pairs | deterministically recoverable from canonical name |
| validation mask behavior | walk-forward transformed row filtered by normalized equality conjunction | partially reconstructable implementation/provenance |
| S04 artifact identity | SHA-256 `940c9feb9d3224f7bc1055dead2c42d71bbb990334f92683a145bd5322224a2a` | frozen input identity in Generation 2 R3 |
| direction provenance | sign/null transformation of frozen S04 `mean_return` | exactly reconstructable historical fact |
| preregistration membership | exactly the 374 significant S04 rows | historical frozen cohort authority for the temporal study |

The 374-name set is unique and reproducible from the locally available frozen
S04 bytes. No historical row identity distinct from canonical name plus source
artifact identity was found.

## Domain C — confirmation candidate domain

The confirmation architecture defines:

| identifier/carrier | content | status |
|---|---|---|
| candidate member identity | opaque `sha256:<64 lowercase hex>` | syntax defined; real 374 values not found |
| candidate manifest | exact tuple of unique member SHA values | carrier contract only |
| candidate manifest identity | canonical hash of contract version and sorted member SHA values | producer exists for manifest identity only |
| execution boundary/package/runtime | propagate `candidate_manifest_identity` | downstream lineage infrastructure |
| publication/release lineage | retains the manifest identity indirectly through execution carriers | infrastructure, not evidence of member materialization |

Downstream modules accept or propagate a manifest identity. They do not expose
the 374 members or establish their historical semantics.

## Missing continuity edge

```text
Historical semantic candidate
    -> canonical name
    -> predicates / S04 membership / direction provenance
    -> [MISSING: approved one-to-one conversion or mapping]
    -> confirmation candidate member SHA
    -> ConfirmationCandidateManifest
    -> manifest identity
    -> confirmation execution lineage
```

The exact missing edge is a content-verifiable mapping from each canonical S04
candidate name to the member SHA supplied to `ConfirmationCandidateManifest`,
together with the member SHA producer and preimage contract.

Cardinality equality cannot substitute for this edge. Historical row order is
also irrelevant because the manifest identity sorts opaque SHA values.
