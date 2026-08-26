# Generation-2C Post-Corrective Production Retry Authority Contract

Status: `FROZEN — RETRY AUTHORITY IMPLEMENTED; PRODUCTION EXECUTION BLOCKED`

## Decision

Generation-2C may establish one independently auditable authority for a
second production attempt after the concurrent-exposure performance
correction. This milestone authorizes authority construction and verification
only. It does not authorize execution, claim creation, publication, or any
production-state mutation.

## Historical predecessor

Attempt 1 remains terminated with disposition:

    TERMINATED_PERFORMANCE_DEFECT

Its exact execution claim remains immutable predecessor evidence at:

    results/strategy_research/generation_2c/
        portfolio_feasibility_execution_claim.json

with raw-byte SHA-256:

    872cba67ac604587e295883a76d26fc86c4fcf5cf73bd5777078ef884b2c68a2

The predecessor claim is consumed. It must not be reused, replaced, removed,
renamed, normalized, or represented as the claim for attempt 2.

## Attempt-2 authority boundary

The new authority namespace is:

    MDE_GENERATION2C_POST_CORRECTIVE_RETRY_AUTHORITY_V1

The exact attempt number is:

    2

The authorization disposition is:

    AUTHORIZED_FOR_POST_CORRECTIVE_RETRY

The canonical authority carrier is:

    docs/strategy-research/generation-2c/
        21-post-corrective-retry-authority-manifest.json

The carrier must bind the predecessor claim and disposition, Contract 19,
corrected evaluator, external production-source authority, execution-control
source authority, production invocation, frozen Generation-2B replay and
artifact authorities, target risk, strategy family, canonical destination,
and the raw bytes of its read-only verifier.

## Verify-only behavior

Verification must fail closed on any identity, path, byte, schema, attempt,
disposition, or scientific binding mismatch. It must also fail if the
canonical Generation-2C production result already exists.

Constructing, loading, and verifying retry authority must not:

- call production preflight, authorization, adapter, invocation, runner, or
  publication surfaces;
- create a new execution claim;
- modify the predecessor claim;
- create the canonical result;
- grant a production GO decision by side effect.

## Deferred execution boundary

The existing V1 execution adapter cannot represent attempt 2 because its
single fixed claim path is already consumed. A future, separately authorized
milestone must define the attempt-2 claim schema/path and adapter binding.

Commitment of this contract and its authority carrier establishes retry
authority only. Production remains blocked pending post-commit verification
and a separate production retry GO / NO-GO decision.
