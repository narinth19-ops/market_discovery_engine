# Candidate Identity Git Provenance

## Relevant sequence

| transition | date/commit | representation before | representation after | conversion evidence |
|---|---|---|---|---|
| T1 historical family and validation | 2026-07-27 artifact, code commit `c9f05824...` | canonical candidate strings and filters | 1,125 evaluated rows, 374 selected names | historical pipeline/provenance present |
| T2 temporal preregistration freeze | 2026-07-30 R3 artifact | selected canonical S04 rows | content-identified 374 cohort and sign-based reference direction | explicit S04 identity and rule |
| T3 ADR-0004 acceptance | `f448c55`, 2026-08-01 | historical 374 canonical candidates | accepted intended confirmation family | no SHA conversion; inventories deferred |
| T4 candidate SHA first appearance | `3b00ca9`, 2026-08-17 | no confirmation member carrier | SHA-only `ConfirmationCandidateManifest` contract | none; values supplied by caller |
| T5 manifest identity infrastructure | `87e7867`, then `c40e8e9` | manifest carrier | accessor/validation around existing manifest identity | set-level identity only |
| T6 verifier and downstream reporting chain | `3f7b61a` and later reporting commits | manifest identity | execution/publication lineage propagation | no member producer or populated set |

## Commit-level findings

The introducing commit `3b00ca9` added only the carrier and unit tests.
Candidate test identities were synthetic repeated hexadecimal characters. The
carrier's first version already required callers to supply SHA values and never
defined their preimage.

Later commits added the manifest identity accessor, import alignment, identity
format enforcement, and a verifier. Git `-S`/`-G` searches found no prior or
later candidate member identity producer. History contained no deleted or
renamed populated manifest, mapping export, or conversion script.

No alternate local/remote branch or tag exposed another authority lineage.

## Provenance conclusion

Code capable of hashing a set of member identities is present. Evidence that
the code ever consumed a real frozen 374-member identity set is absent. The
historical sequence instead shows infrastructure added after ADR-0004, without
an explicit conversion from the accepted canonical-name family.

The bytes of an original bridge cannot be recovered from current Git history.
This supports “never materialized in repository authority” rather than “a
known materialized identity authority was later lost.”
