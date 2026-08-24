# Authority Evidence Artifact Plan

This plan describes possible later artifacts. It does **not** create them and
does not confer scientific authority.

## Candidate semantic mapping

Conceptual name: `candidate-semantic-mapping.csv`

- Purpose: bind each frozen confirmation candidate SHA to one canonical
  historical candidate definition.
- Source: original populated confirmation manifest/member producer plus the
  frozen 374-name S04 cohort.
- Nature: deterministic historical linkage, not a new scientific decision.
- Cardinality: exactly 374 rows.
- Invariants: unique SHA, unique canonical name, complete set equality on both
  sides, no substitutions, canonical parse round-trip.
- Provenance: manifest identity, S04 artifact SHA, mapping producer contract,
  repository commit, and source artifact identities.
- Identity: canonical content identity plus an explicit mapping-contract
  version; ordering must be deterministic and excluded from semantic ambiguity.
- Verification: independent recomputation of every member identity and both set
  projections.
- Current safety: **not materializable**, because the member identity producer
  and populated confirmation set are missing.

## Candidate direction inventory

Conceptual name: `candidate-direction-inventory.csv`

- Purpose: record the historical direction and its derivation for each frozen
  candidate.
- Source: content-identified S04 plus the Generation 2 R3 reference-direction
  contract.
- Nature: reconstructed historical fact; whether it becomes confirmation
  authority is a scientific decision.
- Cardinality: exactly 374 rows after a reliable identity mapping exists.
- Invariants: unique candidate key, direction in `{-1,1,null}`, exact sign/null
  rule, complete cohort coverage, no future-data fields.
- Provenance: S04 SHA, preregistration contract identity/path, rule version,
  derivation timing, and later SHA-to-name mapping identity.
- Identity: canonical content identity that binds source identities and rule.
- Verification: independent re-derivation without inspecting magnitudes beyond
  the sign/null operation.
- Current safety: values are reconstructable, but authority materialization is
  blocked by the identity mapping and scientific interpretation.

## Candidate predicate-selection contract

Conceptual name: `candidate-predicate-selection-contract.md`

- Purpose: normatively specify row-membership semantics while preserving the
  historical validation path.
- Source: focused manifest loader, parser/canonicalizer,
  `WalkForwardCandidateFilter`, walk-forward feature producer, validation
  provenance, observation schemas, and frozen source hashes.
- Nature: historical behavior plus explicit scientific decisions wherever
  historical evidence is ambiguous.
- Cardinality: one versioned contract applying to 374 mapped candidates, with a
  complete feature/value inventory.
- Invariants: AND conjunction, canonical parse round-trip, explicit alias/type/
  null/unknown/missing-column behavior, and feature-version references.
- Provenance: exact code commit and input/cache schema identities.
- Identity: canonical contract identity bound into each later semantic authority
  identity.
- Verification: fixed conformance vectors and historical mask equivalence where
  immutable inputs permit replay.
- Current safety: only the unambiguous historical subset may be drafted; the
  final normative contract requires approval of ambiguity resolutions.

## Candidate semantic source inventory

Conceptual name: `candidate-semantic-source-inventory.json`

- Purpose: enumerate every immutable source used by mapping, predicates, and
  direction reconstruction.
- Source: historical manifests, provenance sidecars, S04, Generation 2 R3
  contracts, repository commits, and the original confirmation member producer
  if recovered.
- Nature: historical provenance only.
- Cardinality: one inventory with exact expected source entries, not an open
  collection.
- Invariants: no missing/unexpected sources, SHA verification, deterministic
  ordering, contract versions, and explicit authority classification.
- Identity: canonical JSON content identity.
- Verification: independent hash and schema verification.
- Current safety: partially materializable, but incomplete until the member
  producer/mapping source is recovered.

## Authority transition and circularity control

```text
immutable historical evidence
    -> deterministic reconstruction with disclosed limits
    -> independent verification
    -> explicit ADR scientific approval
    -> normative Candidate Semantic Authority
```

A generated document cannot cite itself as authority. Reconstruction artifacts
must cite prior immutable sources and remain classified as evidence until an
authorized scientific decision approves their interpretation. In particular,
the scientific owner must decide whether ADR-0004 freezes the outcome-derived
historical direction and must approve every non-historical predicate rule.

No artifact in this plan may be treated as confirmation authority merely
because it is content-addressed.
