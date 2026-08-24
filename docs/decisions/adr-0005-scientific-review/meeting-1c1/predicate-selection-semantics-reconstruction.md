# Predicate-Selection Semantics Reconstruction

Classification: **PARTIALLY_RECONSTRUCTABLE**

## Historical validation path

The focused manifest loader parses each canonical name into a `Candidate`
whose filters are string-valued dimension/value pairs. The recorded Generation
1 validation workflow used `StreamingCandidateValidationRunner`, which used
`WalkForwardCandidateFilter` after the incremental walk-forward transform.

For an already materialized transformed observation row, the historical
selection predicate was:

```text
selected(c, x) = AND over (dimension, value) in c.filters:
                   x[dimension].eq(normalize(dimension, value))
```

The filter returns only selected rows. Missing feature columns raise `KeyError`.
An empty filter returns a copy of all observations, although frozen candidates
are non-empty. Candidate parsing rejects empty definitions, malformed tokens,
empty dimension/value text, and duplicate dimensions.

## Rule classification

| rule | repository behavior | classification |
|---|---|---|
| conjunction | all predicate masks combined with boolean AND | HISTORICALLY_NORMATIVE for the recorded validation path |
| canonical name parsing | `__` components, first `=` split, surrounding whitespace stripped | DETERMINISTICALLY_RECONSTRUCTABLE |
| dimension uniqueness | duplicate dimensions rejected | DETERMINISTICALLY_RECONSTRUCTABLE |
| canonical dimension order | lexical key order in canonicalizer | DETERMINISTICALLY_RECONSTRUCTABLE |
| categorical comparison | pandas Series equality after the explicit normalizer | HISTORICALLY_NORMATIVE for the recorded validation path |
| session normalization | `Asia→asia`, `London→london`, `NewYork→new_york` | HISTORICALLY_NORMATIVE for that validation implementation |
| ATR normalization | `low→low_atr`, `mid→mid_atr`, `high→high_atr` | HISTORICALLY_NORMATIVE for that validation implementation |
| other values | compared without explicit coercion by the filter | DETERMINISTICALLY_RECONSTRUCTABLE |
| numeric comparison | equality only; no range operator in candidate syntax | DETERMINISTICALLY_RECONSTRUCTABLE, subject to upstream column dtype |
| NA behavior | ordinary equality does not select missing values; nullable-mask behavior depends on pandas dtype | IMPLEMENTATION_ACCIDENT until explicitly frozen |
| unknown category | simply yields no equality match if the feature column exists | IMPLEMENTATION_ACCIDENT until explicitly frozen |
| feature absence | raises `KeyError` | DETERMINISTICALLY_RECONSTRUCTABLE but not yet normative |
| bucket/regime production | performed upstream by walk-forward feature transformation | MISSING from the candidate-selection identity/contract |
| type coercion | only the two explicit alias maps; other dtype behavior delegated to pandas | AMBIGUOUS as a future normative contract |
| invalid candidate behavior | parser failure | DETERMINISTICALLY_RECONSTRUCTABLE |

## Inherent semantics versus implementation behavior

The frozen candidate text inherently supplies dimension/value membership and a
conjunctive candidate definition in the historical construction. Exact alias
normalization is demonstrated by the actual validation path. Pandas dtype,
nullable comparison behavior, upstream feature computation, bucket boundary
formation, library version, and cache schema are not fully bound by the
candidate definition itself.

The validation provenance binds workflow version 1, git commit
`c9f05824b7299c27d27ec0d3d649e37f9a8ae8d9`, observation-column inventory, and
content hashes for annual observation partitions. This makes historical replay
possible where those inputs remain available, but it does not itself create an
accepted confirmation semantic contract.

## Ambiguity register

1. Upstream bucket/regime algorithms and their training-state boundaries are
   outside the candidate string.
2. Exact pandas dtype and null comparison behavior are not frozen as scientific
   rules.
3. `CandidateMaskResolver` provides another exact-equality path without the
   walk-forward alias normalizer; it was not the traced streaming validation
   path but makes generic “current implementation” an unsafe authority label.
4. No confirmation SHA-to-canonical-name link identifies which definition to
   apply to a confirmation member.

The historical selection of an already transformed row is reconstructable;
the complete future observation-to-feature-to-membership contract is not.

`PREDICATE_SELECTION_SEMANTICS`: **PARTIALLY_RECONSTRUCTABLE**.
