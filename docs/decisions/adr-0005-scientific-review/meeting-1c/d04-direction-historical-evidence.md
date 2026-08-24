# D04 Direction Historical Evidence

Status: **EVIDENCE_INSUFFICIENT**
Review mode: targeted read-only historical evidence review

## Direction source trace

The 374 canonical candidate names contain feature/value predicates but no
direction token. `ConfirmationCandidateManifest` contains only SHA-256 member
identities and likewise has no direction field.

The temporal-stability source registry defines a nullable
`reference_direction` field (`-1`, `1`, or `null`) in the derived S07
`temporal_candidate_classification.csv` contract. No persisted S07 artifact was
found under `results/` during this review. S07 is also classified by the source
registry as a derived study output, excluded from scientific and run identity;
it would be historical provenance rather than accepted confirmation authority.

Event-level signal direction and generator trade direction exist elsewhere in
the repository, but no reviewed artifact proves a unique projection of either
onto every member of the frozen 374-candidate family.

## Derivation and timing

Repository evidence reviewed here does not establish whether candidate
direction came from:

- candidate syntax;
- a predetermined domain convention;
- the sign of a Generation 1 outcome;
- a selection-stage statistic; or
- another artifact.

It consequently does not establish whether direction was fixed before or after
Generation 1 outcome inspection. No Generation 1 outcome magnitude, p-value,
rank, profit factor, or similar statistic was inspected for this review.

## Coverage

- frozen-family historical names examined: 374;
- explicit candidate-direction records found for those names: 0;
- direction missing: 374;
- conflicting explicit direction records observed: 0;
- zero/tie/null cases determinable from accepted evidence: 0 determinable.

“Conflicting observed records = 0” is not evidence of uniqueness: the mapping
is absent. Direction provenance remains unresolved for all 374 candidates.

## Authority classification

| evidence | classification | consequence |
|---|---|---|
| ADR-0004 direction freeze requirement | ACCEPTED_NORMATIVE_AUTHORITY | Future evidence may not change direction, but the mapping itself is not enumerated. |
| canonical candidate syntax | INSUFFICIENT | No direction component exists. |
| event/generator direction implementations | IMPLEMENTATION_ONLY | No complete candidate-level lineage is established. |
| S07 schema | RECONSTRUCTABLE_PROVENANCE | Defines a possible historical field, but no persisted artifact was found and it is derived output. |
| populated 374-member direction inventory | INSUFFICIENT | Not found. |

## Evidence required

Before D04 can reach a scientific authority decision, produce or locate a
content-addressed historical direction inventory keyed by canonical candidate
name, with exactly 374 unique rows, explicit `-1`/`1` (and any justified null
state), derivation rule, source artifact identities, timing relative to outcome
inspection, and a deterministic link to frozen confirmation identities.

Scientific review must then decide whether ADR-0004 normatively freezes that
historical mapping. This review does not make that decision.
