# Revision and state-persistence requirements

Status: **scientific requirements selected; operational acceptance policy
DEFERRED_TO_D19**

- Every transition persists or reproducibly commits the prior-state identity,
  admitted source identity, transition-contract identity and resulting state
  identity.
- Rerunning identical authoritative inputs under the same contract must produce
  identical snapshots and classifications.
- Corrections, late observations, duplicates and reorderings never mutate
  already authoritative history in place.
- If D19 admits a correction, the system performs full canonical replay from
  the earliest affected state and issues new affected state and run identities.
- A replay must retain linkage to the superseded lineage; it cannot masquerade
  as the original run.
- Missing provenance, ambiguous ordering or incomplete replay is `INVALID`.

D19 must decide which revisions may be accepted and how revision authority is
recorded. D03a requires only that no accepted revision silently changes its
scientific population or state history.
