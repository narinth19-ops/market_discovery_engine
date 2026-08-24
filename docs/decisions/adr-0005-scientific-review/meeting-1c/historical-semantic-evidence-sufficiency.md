# Historical Semantic Evidence Sufficiency

Overall result: **historical semantics are partially recoverable; confirmation
authority mapping is not yet reliable.**

| semantic fact | source | coverage | authority class | ambiguity | sufficient for formal decision |
|---|---|---:|---|---|---|
| candidate identity | `ConfirmationCandidateManifest` contract | required family 374; populated artifact not found | ACCEPTED_NORMATIVE_AUTHORITY for opaque membership format | member preimage/origin unknown | No |
| candidate predicates | S04 canonical names; focused manifest; parser/canonicalizer | 374/374 historical names | IMMUTABLE_HISTORICAL_EVIDENCE + IMPLEMENTATION_ONLY | confirmation SHA mapping absent | Partial |
| mask semantics | `CandidateMaskResolver`; canonical mask encoder; mask-equivalence provenance | historical population covers 374/374 names | IMPLEMENTATION_ONLY + RECONSTRUCTABLE_PROVENANCE | normative resolver/version not frozen | No |
| observation selection | equality comparisons conjoined by AND | syntactically reconstructable for 374/374 historical names | IMPLEMENTATION_ONLY | normalization, typing and null policy differ or remain unfrozen | No |
| direction | no candidate-level artifact found | 0/374 explicit mappings | INSUFFICIENT | absent for all 374 | No |
| direction provenance | S07 schema exists; artifact not found | 0/374 reproducible provenance records | RECONSTRUCTABLE_PROVENANCE in principle | derivation and timing unresolved | No |
| candidate ordering | lexical dimension ordering; manifest member sorting | 374/374 historical names canonical; SHA manifest sorting specified | IMPLEMENTATION_ONLY / accepted manifest contract | ordering domains are not mapped to each other | Partial |
| historical source identity | mask-equivalence manifest/provenance hashes and run IDs | historical package-level coverage includes all 374 names | IMMUTABLE_HISTORICAL_EVIDENCE | no per-member confirmation link | Partial |

## Sufficiency determination

The conceptual required tuple is:

```text
(
  frozen_candidate_identity,
  historical_candidate_definition,
  observation_selection_semantics,
  historical_direction_or_direction_provenance,
)
```

No candidate currently has all four elements joined by repository evidence.
The historical definition component is available for 374 names, but the first
to second mapping is missing and the direction component is absent. Therefore:

- complete tuples: 0/374;
- tuples missing a reliable identity mapping: 374/374;
- tuples missing direction/provenance: 374/374;
- observed incompatible duplicate tuples: 0 (absence does not prove safety).

Classification: **NO_RELIABLE_MAPPING**.

This is a recoverable documentation/authority gap rather than evidence that
historical predicate meaning is fundamentally lost.
