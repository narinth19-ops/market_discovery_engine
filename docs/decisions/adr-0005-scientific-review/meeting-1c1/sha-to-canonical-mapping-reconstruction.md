# SHA-to-Canonical Mapping Reconstruction

Classification: **NOT_RECONSTRUCTABLE**

## Identity producer trace

The narrow trace ends at `ConfirmationCandidateManifest.__init__`. That
constructor accepts candidate identities that are already formatted as
`sha256:<64 lowercase hex>`. It validates type, syntax, and uniqueness, but it
does not produce the member identities. The separate
`compute_confirmation_candidate_manifest_identity` function merely returns the
manifest identity already computed by the carrier.

The only implemented preimage established by repository evidence is the
manifest preimage:

```json
{
  "contract_version": 1,
  "candidates": ["<opaque member identities sorted by UTF-8 bytes>"]
}
```

Its encoding is canonical JSON using UTF-8, sorted object keys, no ASCII
escaping, no NaN values, and compact separators. This creates the manifest
identity; it does not explain any candidate member identity.

## Missing member preimage

No production constructor call, persisted 374-member confirmation manifest,
candidate-identity producer, namespace/version rule, or SHA-to-canonical-name
artifact was found. Tests use synthetic repeated-hex SHA fixtures and therefore
provide contract examples, not historical identity provenance.

Repository evidence cannot determine whether a member SHA hashes:

- a canonical candidate name;
- serialized predicates;
- another identity;
- a namespaced/versioned payload; or
- a representation external to the repository.

Consequently, encoding, prefix, version, ordering, and runtime dependencies of
the member preimage are unknown. Hashing canonical names under plausible rules
would invent a producer contract and cannot establish a match without the
actual confirmation identity set.

## Reconstruction counts

| measure | count |
|---|---:|
| confirmation identities available in a populated historical artifact | 0 |
| canonical historical candidates in the frozen cohort | 374 |
| exact SHA matches established | 0 |
| missing required mappings | 374 |
| duplicate matches observed | 0 |
| unexpected matches observed | 0 |

Zero observed duplicates or unexpected matches is not positive evidence; no
cross-boundary comparison set exists.

## Feasibility conclusion

All 374 canonical historical names are recoverable and unique, but their
confirmation SHA identities cannot be recomputed exactly. The exact missing
link is the member-identity producer/preimage or an original populated manifest
with an immutable one-to-one source mapping.

`SHA_TO_CANONICAL_MAPPING`: **NOT_RECONSTRUCTABLE**.
