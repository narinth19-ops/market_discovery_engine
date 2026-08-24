# Proposed ADR-0004 Clarifying Addendum

Status: **DRAFT — RECOMMENDED_PENDING_GOVERNANCE**

This text is a proposal only. ADR-0004 is not modified by Meeting 1D.1.

## Candidate Family Identity and Later Materialization

For avoidance of doubt, the 374-member family frozen by ADR-0004 is the set of
canonical candidate identifiers in the Generation 1
`focused_validated_edge_report.csv` artifact whose parsed
`is_significant` value is `True`. The source artifact is content-identified as:

```text
sha256:940c9feb9d3224f7bc1055dead2c42d71bbb990334f92683a145bd5322224a2a
```

The resulting set contains exactly 374 unique canonical historical candidate
definitions. Membership is set-valued; lexical ordering is serialization only
and has no scientific ranking meaning.

The SHA-only `ConfirmationCandidateManifest` infrastructure was introduced
after ADR-0004. Repository authority shows no materialized 374-member SHA set,
member-identity producer, or canonical-name-to-member-SHA conversion. That
infrastructure therefore does not replace or reinterpret the family authority
accepted by ADR-0004.

A later additive Candidate Semantic Authority may materialize new explicit
identities for the same 374-member set without constituting candidate
reselection, provided it:

1. proves exact set equality with the content-identified source;
2. adds, removes, replaces, or outcome-ranks no candidate;
3. identifies itself as a new authority event rather than recovered SHA
   history;
4. retains source and ADR provenance;
5. leaves unresolved predicate, direction, outcome, estimand, and statistical
   facts outside the identity until separately approved; and
6. is frozen before eligible future confirmation data become available or are
   exposed.

No future confirmation outcome, support count, rank, p-value, disposition, or
publication objective may participate in semantic materialization.

This clarification changes no member of the ADR-0004 family and authorizes no
confirmation execution.
