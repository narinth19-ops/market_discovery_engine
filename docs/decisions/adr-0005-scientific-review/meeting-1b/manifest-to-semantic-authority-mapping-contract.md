# Manifest-to-Semantic Authority Mapping Contract

- Status: **CONCEPTUAL CONTRACT PREPARED — NOT APPROVED**
- Executable serialization defined: **NO**

## Mapping purpose

The mapping must prove the immutable lineage:

```text
frozen confirmation candidate identity
        ↓
historical canonical candidate definition
        ↓
approved candidate semantic record
```

It must prevent an unchanged frozen identity from being paired with a
different mask, direction, feature transformation, or observation-selection
meaning.

## Required mapping invariants

### One-to-one mapping

Every frozen candidate identity maps to exactly one semantic record under one
semantic authority version. A semantic record must not be assigned to multiple
frozen identities unless an accepted contract explicitly establishes that the
identities are identical rather than merely equivalent.

### Duplicate rejection

Reject:

- duplicate frozen candidate identities;
- duplicate historical canonical candidate definitions;
- duplicate semantic record identities; and
- conflicting mappings for the same candidate.

Mask equivalence must not permit representative substitution.

### Missing-candidate rejection

Every candidate in the frozen 374-member manifest must appear. A missing
semantic mapping prevents semantic-authority completion and confirmation use.

### Extra-candidate rejection

No candidate outside the frozen manifest may enter the semantic authority set.
Historical source artifacts may contain other candidates, but they must not
become confirmation family members through mapping.

### Complete 374-member coverage

Coverage verification must establish:

- manifest count is exactly 374;
- mapping count is exactly 374;
- semantic-record count is exactly 374;
- mapped candidate set equals the manifest candidate set; and
- no top-K, cluster, representative, or support-based substitution occurred.

### Deterministic ordering

The set-level identity requires one approved outcome-independent total order.
Ordering may derive from frozen manifest order or canonical candidate identity,
but the authority must select one rule explicitly. Runtime insertion order is
not authoritative.

## Historical provenance requirements

Each mapping must identify, directly or transitively:

- immutable source artifact identity;
- historical canonical candidate name;
- candidate configuration identity;
- feature/transformation authority identities;
- observation-universe or partition identities relevant to reconstruction;
- canonical parsing and predicate rules;
- historical mask evidence where available;
- source run or package identity; and
- any unresolved provenance limitation.

Historical effects, p-values, rankings, BH facts, profit factor, and win rate
must not enter semantic identity merely because they share a source artifact.

## Reconstruction verification

For each historical canonical candidate, verification must be able to:

1. parse the canonical candidate definition;
2. recover typed feature/value predicates;
3. verify canonical predicate normalization;
4. verify conjunction semantics;
5. resolve referenced feature transformations;
6. reconstruct the candidate selection rule;
7. compare available historical mask identities where authoritative;
8. bind approved direction/provenance facts; and
9. show that the resulting semantic record belongs to the mapped frozen SHA.

Step 9 cannot currently be completed because the accepted SHA-to-canonical
mapping authority has not been identified.

## Stale mapping and mutation rejection

Reject a mapping when:

- source artifact identity changes;
- historical canonical definition changes;
- predicate or transformation facts change;
- direction value or derivation changes;
- authority version changes without a new identity;
- mapping references an obsolete manifest;
- candidate/semantic pair originates from another authority set; or
- a reconstructed record does not match its declared semantic identity.

## Failure cases

- incomplete family coverage;
- missing or extra candidate;
- duplicate or conflicting mapping;
- noncanonical candidate grammar;
- unresolved transformation identity;
- ambiguous direction represented as approved fact;
- outcome or horizon silently inserted as candidate-defining;
- historical result promoted into semantic authority;
- stale source artifact;
- mismatched manifest and semantic set;
- cross-version substitution; and
- mutation with stale authority identity.

Every failure must occur before future evidence is selected or evaluated.

## Verification expectations

A future verifier conceptually must:

- require the exact frozen manifest carrier or its verified identity;
- require an immutable mapping authority;
- independently verify complete set equality;
- reconstruct candidate semantics from approved sources;
- recompute per-record and set-level identities;
- preserve the exact verified candidate/semantic association;
- reject loose identity arguments that bypass semantic records; and
- reject cross-run or cross-authority substitution before observation use.

## No implementation schema

This document defines invariants only. It does not define a dataclass, field
inventory, file format, JSON schema, identity serialization, builder, verifier,
or migration implementation.
