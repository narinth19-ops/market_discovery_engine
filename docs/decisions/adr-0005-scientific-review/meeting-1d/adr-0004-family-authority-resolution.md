# ADR-0004 Family Authority Resolution

Status: **RECOMMENDED_PENDING_GOVERNANCE**

## Canonical family source

The scientific source is the logical set of exactly 374 canonical candidate
names defined by:

```text
focused_validated_edge_report.csv
    WHERE is_significant = True
```

under the artifact content identity:

```text
sha256:940c9feb9d3224f7bc1055dead2c42d71bbb990334f92683a145bd5322224a2a
```

This is not authority merely because a convenient CSV exists. ADR-0004 states
that the intended family is all 374 raw canonical candidates that were
BH-significant in the frozen Generation 1 family. The Generation 2 R3 input
inventory independently identifies this exact S04 artifact as the cohort and
reference-direction source, and the source contract defines the validated
cohort view as filtering `is_significant=True`.

## Reproduction properties

- cardinality: exactly 374 unique canonical names;
- duplicates: 0;
- selected names absent from the focused 1,137-row manifest: 0;
- selected names absent from the mask-equivalence population: 0;
- extras within the logical selected view: 0 by definition and verified count;
- missing selected rows relative to ADR-0004 cardinality: 0.

Membership is set-based. Candidate ordering has no scientific meaning. A
future canonical lexical byte ordering may be used only for serialization and
identity determinism.

## Authority consequence

The historical family is authoritative and unambiguous. The later SHA-only
manifest does not supersede it because actual member identities were never
materialized.

## ADR-0004 impact

Recommended impact: **CLARIFYING_ADDENDUM**.

The addendum should record the exact S04 content identity, logical membership
view, set semantics, and R6 finding. It must state that membership is unchanged
and that any later semantic identity is a new materialization of the same
family. This is provenance clarification, not candidate reselection or
scientific redesign.

No ADR-0004 file is changed in this milestone.
