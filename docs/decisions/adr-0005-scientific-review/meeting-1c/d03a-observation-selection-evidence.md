# D03a Observation Selection Evidence

Status: **EVIDENCE_PARTIAL**
Review mode: targeted read-only historical evidence review

## Repository trace

The verified historical chain is:

```text
focused_validated_edge_report.csv (374 selected canonical names)
    -> focused_depth_4_candidate_manifest.csv
    -> CandidateParser
    -> canonical_candidate_name
    -> candidate predicate mapping
    -> CandidateMaskResolver / WalkForwardCandidateFilter
    -> historical mask-evidence packages
```

This is historical evidence, not accepted confirmation authority. No populated
`ConfirmationCandidateManifest` artifact was found that connects its opaque
SHA-256 members to these canonical names.

## Candidate predicate representation

- A candidate name is a `__`-separated sequence of `dimension=value` tokens.
- `CandidateParser` splits once on `=`, trims dimension and value text, rejects
  empty or duplicate dimensions, and returns string-valued predicates.
- `canonical_candidate_name` orders dimensions lexically by name and joins them
  with `__`.
- Historical depth is therefore the number of parsed predicates; the focused
  manifest also stores `non_base_depth` and `total_depth` as historical fields.
- Feature names and bucket/regime values are present directly in the canonical
  candidate strings. The review did not reinterpret those values.

## Selection semantics

`CandidateMaskResolver` implements conjunction: each predicate is compared by
exact equality and masks are combined with boolean AND. It fails if a required
column is absent. The canonical mask encoder requires a non-nullable boolean
Series of the exact partition length and binds partition/order/index/fold facts
into mask evidence.

There is also a historical `WalkForwardCandidateFilter` path that normalizes
selected string values before equality comparison (including session and ATR
regime aliases). This is evidence that normalization ownership must be frozen
explicitly; the canonical candidate string alone does not establish which
execution path or normalization table is normative for confirmation.

Pandas equality normally maps missing feature values to non-selection, while
the canonical mask encoder rejects nullable output masks. The repository
evidence does not yet elevate that behavior into an accepted confirmation
missing-value contract.

## Source classification

| source | classification | reason |
|---|---|---|
| ADR-0004 frozen family statement | ACCEPTED_NORMATIVE_AUTHORITY | Freezes family membership and forbids adaptation, but does not enumerate predicate semantics. |
| `focused_validated_edge_report.csv` | IMMUTABLE_HISTORICAL_EVIDENCE | Identifies the 374 historical selected canonical names. |
| `focused_depth_4_candidate_manifest.csv` | IMMUTABLE_HISTORICAL_EVIDENCE | Contains all 374 names and historical depth metadata. |
| mask-equivalence input package and provenance | RECONSTRUCTABLE_PROVENANCE | Content hashes and run/source identities establish historical lineage. |
| parser, canonicalizer and mask resolver | IMPLEMENTATION_ONLY | Precisely describe current behavior but are not accepted scientific authority. |
| walk-forward normalization path | AMBIGUOUS | Demonstrates a second normalization behavior whose authority for confirmation is unresolved. |
| `ConfirmationCandidateManifest` | INSUFFICIENT | Stores only opaque SHA identities; no populated 374-member artifact or semantic mapping was found. |

## Coverage and ambiguity

Read-only set comparison established:

- historical selected cohort: 374 unique canonical names;
- selected names missing from the 1,137-row focused manifest: 0;
- selected names missing from the 1,953-row mask-equivalence population: 0;
- duplicate selected canonical names: 0 after uniqueness normalization.

This proves historical-name coverage, not confirmation-identity coverage. The
374 predicate definitions are syntactically reconstructable. Their normative
feature schema, normalization path, comparison typing, and missing-value rules
remain unfrozen.

## Exact remaining gaps

1. An immutable one-to-one mapping from each frozen confirmation SHA identity
   to one canonical historical candidate name.
2. An approved feature-schema/version reference for every predicate.
3. An approved normalization and comparison contract, including null behavior.
4. A binding to the historical observation-selection implementation or an
   equivalent normative semantic specification.
5. A deterministic evidence artifact showing all 374 mappings and rejecting
   duplicates, omissions, and substitutions.

These are recoverable authority/evidence gaps. D03a is not ready for formal
approval on repository evidence alone.
