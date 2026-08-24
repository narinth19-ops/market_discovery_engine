# Candidate Semantic Authority Models

- Status: **OPTIONS ANALYZED — NONE APPROVED**

## Option A — Extend Confirmation Candidate Manifest

Bind semantic facts directly into each manifest member.

- **Single source of truth:** Strong if manifest owns both membership and
  semantics.
- **ADR-0004 compatibility:** Potentially strong, but changes the current
  SHA-only manifest contract.
- **Provenance confusion:** Moderate; historical provenance must remain
  explicitly sourced rather than rewritten as inherent truth.
- **Mutation detection:** Strong after semantic fields enter manifest identity.
- **Identity continuity:** Existing manifest identity would change.
- **Scalability:** Manageable for 374 candidates but potentially large.
- **Pre-exposure verification:** Strong.
- **Duplicate ownership risk:** Moderate if statistical contract repeats facts.
- **Versioning/migration:** Required; current public contract and identity
  preimage would need a new version.
- **Scientific meaning:** Could preserve meaning if mapping is authoritative;
  could silently redefine it if gaps are filled without scientific review.

## Option B — Dedicated Immutable Candidate Semantic Authority

Create a separate future authority mapping each frozen candidate identity to
its semantic core. The existing manifest preserves family membership, while
the statistical contract and run bind the semantic authority identity.

- **Single source of truth:** Strong when this is the sole owner of semantic
  facts.
- **ADR-0004 compatibility:** Strong; directly supplies the deferred mask and
  direction inventory.
- **Provenance confusion:** Low if every semantic fact cites its historical or
  scientific provenance.
- **Mutation detection:** Strong through a separate immutable authority
  identity.
- **Identity continuity:** Existing candidate and manifest identities can
  remain historical lineage keys.
- **Scalability:** Strong; one ordered 374-entry authority.
- **Pre-exposure verification:** Strong when manifest membership and semantic
  coverage are verified jointly.
- **Duplicate ownership risk:** Low if other contracts reference rather than
  repeat semantic facts.
- **Versioning/migration:** New authority contract required; existing identity
  formulas need not be modified during this design phase.
- **Scientific meaning:** Preserves a clean distinction between candidate
  meaning and statistical evaluation.

### Review disposition

```text
RECOMMENDED FOR FORMAL REVIEW — NOT APPROVED
```

Option B is structurally dominant in the current evidence because the existing
manifest is SHA-only, ADR-0004 explicitly defers a preregistered mask/direction
inventory, and backward-compatible candidate identities should not silently
change. Recommendation remains conditional on recovering an authoritative
SHA-to-candidate mapping.

## Option C — Statistical Contract Owns Candidate Semantics

Place mask, direction, outcome, and related semantic facts inside ADR-0005's
statistical contract.

- **Single source of truth:** Strong within one confirmation contract.
- **ADR-0004 compatibility:** Possible, but candidate identity becomes coupled
  to one statistical evaluation design.
- **Provenance confusion:** Moderate to high; candidate definition and test
  method can blur.
- **Mutation detection:** Strong if all facts are identity-bound.
- **Identity continuity:** Existing manifest remains, but semantic continuity
  depends entirely on the statistical contract.
- **Scalability:** Feasible but contract becomes large and heterogeneous.
- **Pre-exposure verification:** Strong.
- **Duplicate ownership risk:** High if future confirmation contracts repeat
  the same candidate semantics.
- **Versioning/migration:** New statistical contract version required.
- **Scientific meaning:** Risks treating a change of method as a change of
  candidate or vice versa.

## Option D — Existing Generation 1 Artifact as Authority

Use an accepted immutable historical artifact and an explicit derivation
contract to reconstruct semantic facts.

- **Single source of truth:** Potentially strong for historical predicates and
  masks.
- **ADR-0004 compatibility:** Conditional; ADR-0004 preserves historical
  artifacts but classifies their statistical results as exploratory.
- **Provenance confusion:** Highest risk unless semantic columns are isolated
  from historical results.
- **Mutation detection:** Strong for byte-frozen artifacts.
- **Identity continuity:** Could preserve historical canonical names.
- **Scalability:** Strong for 374 candidates.
- **Pre-exposure verification:** Possible for masks if the SHA mapping and
  derivation are complete.
- **Duplicate ownership risk:** Moderate if a new contract republishes facts.
- **Versioning/migration:** A new accepted derivation authority is still
  required.
- **Scientific meaning:** Cannot supply missing direction, outcome, or horizon
  authority merely because historical files exist.

The candidate-mask equivalence package is useful immutable provenance. It
binds a candidate population, candidate configuration, feature contract,
observation partitions, and historical mask evidence. It is not currently an
accepted confirmation semantic authority and does not map the SHA-only
confirmation manifest to all required semantics.

## Option E — Manifest-to-Historical Derivation Bridge

Create an immutable authority that maps existing manifest SHA identities to
canonical historical candidates, then references separately approved semantic
facts.

- **Single source of truth:** Strong for lineage mapping, weaker if semantics
  are scattered.
- **ADR-0004 compatibility:** Strong as a backward-compatible bridge.
- **Provenance confusion:** Low for mapping; unresolved for new direction and
  outcome choices.
- **Mutation detection:** Strong.
- **Identity continuity:** Excellent.
- **Scalability:** Strong.
- **Pre-exposure verification:** Strong for mapped facts.
- **Duplicate ownership risk:** Low if bridge owns mapping only.
- **Versioning/migration:** New bridge contract required.
- **Scientific meaning:** Does not by itself resolve missing direction/outcome
  authority.

Option E may be a component of Option B rather than a complete alternative.

## Comparative conclusion

| Option | Separation of candidate/statistics | Backward compatibility | Authority completeness | Primary risk |
|---|---|---|---|---|
| A | Moderate | Low without version migration | Potentially complete | Changes manifest identity and API |
| B | Strong | Strong | Potentially complete | Requires new accepted authority and mapping |
| C | Weak to moderate | Moderate | Potentially complete | Conflates candidate and test ownership |
| D | Moderate | Strong | Incomplete today | Promotes provenance into authority |
| E | Strong for mapping | Strong | Incomplete alone | Semantic facts remain distributed |

Formal review should evaluate Option B with an Option E-style immutable mapping
component. No production carrier or identity formula is authorized here.
