# D32 — Future-Data Custody Authority

## Metadata

- Decision ID: `D32`
- Status: **EXTERNAL AUTHORITY NO LONGER MANDATORY — SOLO CUSTODY CONTROL SPECIFICATION REQUIRED**
- Registry state: `IN_REVIEW`
- Custody authority assigned: **NO**
- Related meeting: Meeting 0 — Governance and Authority Assignment
- ADR status changed: **NO**

## Decision question

What independent authority should establish and preserve future-data
eligibility, provenance, immutability, revision state, access control, and
custody before confirmation execution?

## Current scope correction

No external custodian is mandatory. The owner may operate custody only through
a preregistered solo-control specification binding eligibility cutoff,
provenance, immutable input identity, revision state, access/run records,
result sealing, and new-run identity rules. Unprovable integrity invalidates the
run.

The independent-human requirements below are retained as a **HISTORICAL
STRONGER-GOVERNANCE PROPOSAL**, not the current mandatory critical path.

## Proposed custody responsibilities

The future Data Custody Authority would be responsible for:

- verifying the eligibility cutoff;
- verifying source availability time;
- verifying source and retrieval provenance;
- enforcing isolation from discovery data;
- controlling access before and after eligibility lock;
- establishing immutable input bytes or canonical content identity;
- verifying the future-input identity;
- enforcing the approved revision policy;
- retaining custody and access evidence;
- providing custody approval before execution; and
- escalating custody incidents.

These responsibilities are proposed and grant no current authority.

## Independence requirements

- Data modification and eligibility approval must not remain under one
  unilateral authority.
- The custodian must not select estimands, inference methods, thresholds,
  multiplicity mechanics, or dispositions.
- The custodian must not select, extend, truncate, revise, or replace data in
  response to observed outcomes.
- Custody review must remain independent of sole execution and publication
  control.
- Future-data access, Generation 1 involvement, implementation ownership, and
  publication incentives must be disclosed.

## Custody veto boundaries

The proposed custody veto would apply when:

- eligibility cannot be verified;
- availability-time evidence is missing;
- provenance is incomplete or inconsistent;
- an unauthorized revision or replacement occurred;
- access occurred before authorization;
- locked data and future-input identity disagree;
- data were extended or truncated after lock; or
- execution targets an unlocked or substituted input.

Unresolved eligibility, provenance, immutability, or identity failure should
not be overridable into a valid independent-confirmation run. This boundary
remains proposed pending governance approval.

## Revision policy dependency

D32 depends on an approved dataset revision policy defining:

- eligible revision events;
- the latest point at which revisions may be accepted;
- when a new future-input identity is required;
- when a new confirmation run identity is required;
- whether a locked input may ever be replaced; and
- how vendor corrections are distinguished from researcher selection.

No revision policy is selected by this record.

## Failure escalation dependency

Custody failure escalation depends on approved decisions for:

- stop-execution authority;
- independent custody review;
- exposure-ledger handoff;
- candidate/family/run invalidation scope;
- retry and rerun authorization; and
- non-overridable veto handling.

The custodian should identify and preserve the failure evidence but should not
unilaterally define statistical invalidation consequences.

## Approval requirements

- governance model approved;
- custody authority boundary approved;
- authority and independent reviewer assigned later;
- revision and access policies approved;
- custody evidence requirements approved;
- veto and escalation semantics approved;
- conflicts and recusals resolved; and
- assignment and approval evidence recorded.

## Remaining blockers

- no custody authority assigned;
- no independent custody reviewer assigned;
- revision policy unresolved;
- access-control authority unresolved;
- evidence schema unresolved;
- failure and invalidation scope unresolved;
- veto override semantics unresolved; and
- governance model not approved.

## Forbidden-source attestation

- Future confirmation outcomes accessed: **NO**
- Outcome-driven data selection authorized: **NO**
- Implementation-driven custody rule selected: **NO**

## Decision state

```text
PROPOSED — NOT APPROVED
```
