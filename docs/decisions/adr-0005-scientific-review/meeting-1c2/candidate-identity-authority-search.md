# Candidate Identity Authority Search

## Search scope

The targeted read-only search covered current source, tests, scripts, docs,
ignored local `results/`, tracked Git history, deleted/renamed paths, branches,
tags, and references in `.gitignore` and artifact inventories. No historical
commit was checked out.

## Evidence classification

| evidence source | finding | classification |
|---|---|---|
| ADR-0004 | accepts the 374 raw canonical historical candidates; explicitly defers candidate direction and mask inventories | AUTHORITATIVE |
| Generation 1 S04 + Generation 2 R3 input identity | preserves exact historical cohort and direction source | DERIVED_BUT_VERIFIABLE |
| focused candidate manifest and provenance | preserves canonical historical definitions | DERIVED_BUT_VERIFIABLE |
| `ConfirmationCandidateManifest` | validates opaque member SHAs and computes set-level manifest identity | AUTHORITATIVE for carrier contract, not member meaning |
| confirmation execution/package lineage | propagates only `candidate_manifest_identity` | NON_AUTHORITATIVE for member mapping |
| confirmation manifest tests | use repeated-hex synthetic values | TEST_ONLY |
| Meeting 1 documents | analyze the same missing bridge | DOCUMENTARY_ONLY |
| `results/` references | historical outputs exist locally but are globally ignored | AMBIGUOUS custody; no confirmation manifest reference found |
| Git branches/tags/deletions | no alternate branch, tag, deleted producer, or deleted populated manifest found | no recovery evidence |

## Populated artifact search

No serialized confirmation-family export, 374-member SHA list, confirmation
candidate mapping, generated confirmation manifest, package snapshot, or
release artifact containing real member identities was found. No source or
documentation names an expected filename, path, content identity, producer,
custodian, or verification procedure for such an external artifact.

The repository globally ignores `results/`, so an untracked generated artifact
could theoretically have existed. That possibility is not sufficient for R3:
repository authority does not prove that a specific external frozen artifact
exists or state how to verify it.

## External-artifact answer

Could an untracked populated manifest physically exist outside Git? **Yes, in
principle.**

Does repository authority establish that it should exist? **No.** There is no
expected path pattern, artifact identity, producer invocation, cardinality
attestation, custody record, or external manifest hash. Recovery of an unknown
file would require independent authenticity evidence before it could alter the
classification.
