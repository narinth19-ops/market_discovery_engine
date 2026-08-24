# Manifest-to-Historical Semantic Mapping Evidence

Classification: **NO_RELIABLE_MAPPING**

## Candidate mapping chain available today

```text
ADR-0004: family cardinality 374
    -> historical S04 selected rows: 374 unique canonical names
    -> focused manifest: all 374 names present
    -> mask-equivalence population: all 374 names present

ConfirmationCandidateManifest
    -> tuple of opaque sha256 identities
    -> no persisted 374-member confirmation manifest found
    -> no sha256-to-canonical-name mapping found
```

The upper historical-name chain is deterministic. The connection between that
chain and the confirmation manifest is absent.

## Source artifacts

- `results/focused_depth_4_validation_c9f05824b729_20260727T015524Z/focused_validated_edge_report.csv`
- `results/focused_depth_4_candidate_manifest.csv`
- `results/candidate_mask_equivalence_input_8519354c_2a04a5c0/candidate_mask_equivalence_input_population.csv`
- the corresponding mask-equivalence `manifest.json` and `provenance.json`
- `src/research/reporting/confirmation_candidate_manifest.py`

The mask-equivalence package records content digests, a candidate-population
identity, scientific-universe identity, source artifact hashes, and source run
identities. It is useful historical provenance but does not identify the
confirmation SHA member corresponding to each canonical name.

## Coverage and uniqueness results

| check | result |
|---|---:|
| unique historical selected candidates | 374 |
| selected candidates absent from focused manifest | 0 |
| selected candidates absent from mask-equivalence population | 0 |
| duplicate selected names after canonical set construction | 0 |
| frozen confirmation SHA identities mapped to historical names | 0 |
| missing SHA-to-name mappings | 374 |
| observed conflicting SHA-to-name mappings | 0 |

The final two counts treat the ADR-0004 family cardinality as the required
mapping domain. Because no populated confirmation manifest was found, the
review cannot compare actual SHA values, prove uniqueness across that boundary,
or rule out semantic substitution.

## Collision and duplicate analysis

Historical canonical names are unique within the 374-row selected set. No
duplicate candidate entry was observed in the compared historical sets.
Cryptographic collision analysis is not the blocker. The blocker is that the
preimage/origin of each confirmation member SHA and its exact historical name
are not represented together in an immutable artifact.

## Deterministic reconstruction and failures

Given a historical canonical name, its predicate dictionary and canonical
ordering can be reconstructed deterministically by current code. The following
cannot be reconstructed from the confirmation identity alone:

- its historical canonical name;
- its exact predicate semantic version;
- its direction;
- its direction provenance;
- its outcome semantics.

The smallest missing artifact is a content-addressed, exactly-374-row mapping
that binds each frozen confirmation candidate SHA to its canonical historical
name and source identities. Direction should be linked by the same key, but it
must remain separately attributable so scientific authority can approve or
reject its provenance without rewriting candidate membership.

Until that artifact exists and is independently checked for cardinality,
uniqueness, completeness, and source hashes, the mapping classification remains
`NO_RELIABLE_MAPPING`.
