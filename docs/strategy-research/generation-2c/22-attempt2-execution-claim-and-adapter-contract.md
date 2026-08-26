# Generation-2C Attempt-2 Execution Claim and Adapter Contract

Status: `FROZEN — EXECUTION BOUNDARY IMPLEMENTED; PRODUCTION BLOCKED`

## Decision

Generation-2C attempt 2 requires a distinct, exclusively created execution
claim and a dedicated adapter that consumes the committed post-corrective
retry authority. This milestone implements and tests that boundary only. It
does not authorize or execute production.

## Historical isolation

The attempt-1 claim remains immutable at:

    results/strategy_research/generation_2c/
        portfolio_feasibility_execution_claim.json

Attempt 2 uses only:

    results/strategy_research/generation_2c/
        portfolio_feasibility_execution_claim_attempt_2.json

The paths must never alias. The attempt-1 bytes must not be modified by the
attempt-2 adapter.

## Claim semantics

The attempt-2 claim uses contract version 1 and namespace:

    MDE_GENERATION2C_POST_CORRECTIVE_ATTEMPT2_EXECUTION_CLAIM_V1

It binds attempt number 2, retry authority, predecessor claim SHA-256,
corrective authority, execution-control authority, corrected evaluator,
external production-source authority, production invocation bytes, execution
boundary authority, canonical result destination, its own distinct claim
destination, predecessor-reuse prohibition, and a canonical claim identity.

Claim identity is SHA-256 over canonical compact sorted-key JSON excluding
the `claim_identity` field.

## Execution order

The adapter must perform exactly:

1. validate the retry-authority type;
2. load and verify the attempt-2 execution-boundary authority;
3. verify the retry authority against repository state;
4. exclusively create and durably flush the attempt-2 claim;
5. invoke the existing canonical Generation-2C production invocation using
   only science bound by retry authority.

Claim creation precedes evaluator invocation so failed attempts remain
auditable. `O_EXCL` prevents collisions, second invocation, and reuse.

## Mutation boundary

Before execution, the attempt-2 claim and canonical result must both be
absent. The first permitted mutation is attempt-2 claim creation. A successful
canonical invocation may then create:

    results/strategy_research/generation_2c/
        portfolio_feasibility_result.json

No alternate result path is authorized.

## Source authority

The canonical execution-boundary carrier is:

    docs/strategy-research/generation-2c/
        23-attempt2-execution-boundary-authority-manifest.json

It binds this contract and the dedicated attempt-2 adapter source as raw
bytes, along with the committed retry-authority identity and exact claim and
result paths.

## Production status

Implementation, testing, verification, or commitment of this boundary does
not authorize production. Post-commit verification and a new GO / NO-GO
decision are required before the callable entry point may be invoked.
