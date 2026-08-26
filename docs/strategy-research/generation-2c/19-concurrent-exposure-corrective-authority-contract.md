# Generation-2C Concurrent-Exposure Corrective Authority Contract

Status: `CORRECTIVE IMPLEMENTATION AUTHORIZED — PRODUCTION RETRY BLOCKED`

## Decision

The implementation of `aggregate_concurrent_exposure` may replace the
superseded full trade scan with an event-sweep implementation. This authority
changes implementation performance only and preserves the scientific
semantics recorded in Contract 05 and Defect Record 18.

This contract does not authorize production execution or publication.

## Required algorithmic boundary

The corrective implementation must scale with input events and materialized
exposure output rather than the Cartesian product of trades and minutes:

    O(trades * log(trades)
      + event minutes * peak active trades * log(peak active trades)
      + materialized exposure minutes)

The frozen replay peak active-trade count is exactly 9. Active snapshots must
preserve canonical input order so contextual `Decimal` addition remains
byte-for-byte consistent with the superseded minute-scan evaluator.

The implementation must preserve inclusive interval semantics by applying
entries before an event-minute snapshot and exits after that snapshot.

## Regression authority

The correction requires:

1. the existing frozen evaluator tests;
2. a differential comparison against the superseded minute-scan semantics;
3. simultaneous entry and exit coverage;
4. zero-duration trade coverage;
5. same-strategy overlap coverage;
6. exposure-gap coverage;
7. a scaling guard proving timestamps are not reread for every
   trade-minute pair;
8. the runner and publication suites;
9. external source-authority verification.

## Corrected source authority

Corrected evaluator path:

    src/research/strategy/
        generation2c_portfolio_feasibility_evaluator.py

Corrected raw-byte SHA-256:

    4660d35099ce72904ecda94240bc69ece70d72a8bec39d0cdd1f04c582aad3a7

The revised external production-source authority identity is:

    sha256:53da07d8663d6e05a62e442e4e5388b4c349ff9883e4b3e922eceb9ff1e75b98

The remaining five production-source identities remain unchanged.

## Original attempt isolation

The original execution claim SHA-256 remains:

    872cba67ac604587e295883a76d26fc86c4fcf5cf73bd5777078ef884b2c68a2

That claim is consumed and cannot authorize the corrected source bytes.

The canonical production result must remain absent throughout corrective
implementation and validation. A new execution attempt requires a distinct,
explicit, one-time corrective authorization and preflight after these changes
are committed and frozen.
