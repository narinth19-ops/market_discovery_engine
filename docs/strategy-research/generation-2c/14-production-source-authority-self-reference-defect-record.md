# Generation-2C Production Source-Authority Self-Reference Defect Record

Status: `CONFIRMED — CONTRACT-13 GREEN IMPLEMENTATION BLOCKED`

## Decision

Generation-2C production execution remains blocked.

The corrected production code-authority design frozen by Contract 13 removes
the earlier literal Git HEAD equality deadlock, but introduces a second
self-referential authority defect.

No Generation-2C production execution or publication occurred while
establishing this defect.

## Repository checkpoint

The defect is confirmed from:

    branch:
        feature/interaction-discovery

    RED checkpoint:
        bbca36b4114369af71d37ebb21b29d0ac28623ee

The working tree is clean.

## Contract-13 production invocation authority

Contract 13 freezes the production invocation source:

    src/research/strategy/
        generation2c_production_invocation.py

with SHA-256:

    cadb75d74f3f55056e80c54865622d18070149e27cb2490c09a1953a0591157a

That identity corresponds to the source bytes present before the proposed
Contract-13 GREEN implementation.

## RED requirement

The committed RED contract requires the production invocation module itself to
introduce:

    GENERATION2C_AUTHORIZED_SOURCE_SHA256

and:

    _verify_production_source_authority(...)

and to invoke that source-byte verifier before ingress or scientific
evaluation.

The required inventory includes:

    generation2c_production_invocation.py

itself.

## Confirmed self-reference

To satisfy the RED contract,
`generation2c_production_invocation.py` must change.

Changing that file changes its SHA-256.

Therefore the resulting GREEN implementation cannot simultaneously:

1. contain the newly required source-authority inventory and verifier; and
2. retain the Contract-13 frozen SHA-256
   `cadb75d74f3f55056e80c54865622d18070149e27cb2490c09a1953a0591157a`
   for that same file.

Replacing the frozen SHA-256 with the new file SHA-256 inside that same source
would alter the source bytes again and therefore alter the SHA-256 again.

The requirement is self-referential and has no stable literal solution.

## Failed GREEN evidence

A minimal attempted GREEN implementation introduced:

- the six-source authority inventory;
- `_verify_production_source_authority`;
- removal of literal HEAD equality;
- source verification before Generation-2B loading, ingress, and runner.

That implementation changed the production invocation SHA-256 from:

    cadb75d74f3f55056e80c54865622d18070149e27cb2490c09a1953a0591157a

to:

    352a3bd6b1ac2b29e82a230b07eaf963e999d43daba08b474858f71115762a69

The other five frozen Generation-2C production source identities remained
byte-identical.

The attempted GREEN change was reverted and was not committed.

## Scientific scope unaffected

This defect does not invalidate or alter:

- Generation-2B historical artifact authority;
- Generation-2B replay artifact authority;
- replay semantic identity;
- replay trade count of 584,914;
- Generation-2C target risk `"0.001"`;
- frozen nine-strategy family;
- sized-trade replay ingress semantics;
- portfolio-feasibility evaluator semantics;
- runner semantics;
- canonical result semantics;
- publication semantics.

The defect concerns only implementation-authority representation.

## Required correction principle

The authority value used to verify production source bytes must not be stored
inside a source file whose own bytes are included in that authority set.

A valid successor design must separate:

1. authoritative production source bytes;
2. immutable authority data describing those bytes; and
3. the runtime verifier that consumes that authority.

The authority carrier and verifier must not create an identity cycle.

## Acceptable authority shapes

A successor design may use an immutable external authority carrier such as:

- a committed canonical JSON manifest;
- a dedicated authority document;
- a release artifact;
- another immutable representation outside the verified production source set.

The verifier may read that external authority and hash the frozen production
sources.

The verifier itself must either:

- be outside the source set it verifies; or
- be verified by a distinct non-circular higher-level authority.

## Prohibited correction

The defect must not be corrected by:

- updating a self-hash until tests happen to pass;
- excluding source verification entirely;
- accepting arbitrary production source bytes;
- weakening clean-working-tree protection without replacement;
- changing replay trades;
- changing strategy membership;
- changing target risk;
- changing Generation-2C scientific logic;
- changing canonical publication semantics;
- executing production before successor authority is frozen and tested.

## Production status

The canonical production destination must remain absent:

    results/strategy_research/generation_2c/
        portfolio_feasibility_result.json

No Generation-2C production execution is authorized under Contract 13.

## Supersession requirement

Contract 13 and its RED implementation contract remain historical evidence of
the attempted correction.

A successor authority contract must explicitly supersede only the defective
self-referential source-authority mechanism.

It must preserve all unaffected scientific and upstream authorities.

## Next milestone

The next milestone is:

    Generation-2C External Production Source Authority Contract

That contract must define a non-self-referential external authority carrier
and verify-before-evaluate runtime boundary before a new RED phase begins.
