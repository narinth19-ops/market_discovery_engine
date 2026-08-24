# D33 — Exposure-Ledger Authority

## Metadata

- Decision ID: `D33`
- Status: **EXTERNAL AUTHORITY NO LONGER MANDATORY — SOLO EXPOSURE CONTROL SPECIFICATION REQUIRED**
- Registry state: `IN_REVIEW`
- Exposure authority assigned: **NO**
- Related meeting: Meeting 0 — Governance and Authority Assignment
- ADR status changed: **NO**

## Decision question

What independent authority should prevent, detect, record, audit, and escalate
access to result-bearing information before complete-family evaluation and
sealing?

## Current scope correction

No external exposure authority is mandatory. The owner may operate exposure
controls only under a preregistered solo specification with no-peeking rules,
deterministic access/run evidence where feasible, sealed family results,
incident preservation, and fail-closed invalidation. Undetectable or unresolved
exposure makes the run invalid.

The independent-human requirements below are retained as a **HISTORICAL
STRONGER-GOVERNANCE PROPOSAL**, not the current mandatory critical path.

## Proposed exposure authority responsibilities

The Exposure Authority would be responsible for:

- governing the exposure-ledger process;
- reviewing access to monthly evidence and intermediate results;
- defining and maintaining result-bearing information classifications;
- approving safe operational telemetry;
- auditing access events and authorization evidence;
- investigating suspected peeking;
- preserving immutable incident evidence;
- issuing proposed stop-run or stop-release instructions;
- referring incidents to the approved invalidation authority; and
- verifying no-peeking attestations before scientific release.

These responsibilities are proposed and grant no current authority.

## Result-bearing information classification responsibility

The authority would maintain a reviewed classification covering at least:

- monthly candidate outcomes;
- candidate effects and test statistics;
- raw and adjusted p-values;
- candidate rankings;
- partial support counts when informative;
- evaluability and threshold indicators;
- candidate dispositions; and
- family-level result summaries.

Operational health information may be exposed only after an approved review
establishes that it cannot reveal candidate or family results. No
classification rule is finalized by this record.

## Audit responsibility

The proposed audit boundary would require durable evidence of:

- actor or authority identity;
- access time;
- accessed resource identity;
- access classification;
- authorization basis;
- incident classification;
- investigation status;
- stop-run or stop-release action;
- invalidation referral; and
- approval references.

The Exposure Authority must not solely audit systems it operates, delete or
rewrite audit history, or solely adjudicate an incident in which it is a
subject.

## Stop-run authority proposal

The Exposure Authority should be able to stop execution or release while:

- intermediate result exposure is suspected;
- access authorization cannot be verified;
- unsafe telemetry is available;
- audit records are missing or altered;
- access controls were bypassed; or
- no-peeking attestation cannot be completed.

The exact veto holder, permanence, and escalation process remain unapproved.

## Invalidation handoff dependency

The exposure authority should preserve and classify incident evidence, then
refer scientific consequences to the authority established by D25 and D35.

The handoff must define:

- incident evidence requirements;
- candidate/family/run scope assessment;
- custody-authority participation;
- independent scientific review;
- retry or rerun consequences; and
- release-blocking duration.

The Exposure Authority should not silently select statistical invalidation
scope, and unresolved exposure integrity should prevent release.

## Approval requirements

- governance model approved;
- exposure authority and independent audit boundaries approved;
- authority and reviewer assigned later;
- result-bearing classification approved;
- immutable audit expectations approved;
- stop-run and veto semantics approved;
- invalidation handoff approved;
- conflicts and recusals resolved; and
- assignment and approval evidence recorded.

## Remaining blockers

- no exposure authority assigned;
- no independent audit reviewer assigned;
- result-bearing classification incomplete;
- exposure-ledger evidence requirements unapproved;
- stop-run veto semantics unapproved;
- incident escalation authority unassigned;
- invalidation scope unresolved; and
- governance model not approved.

## Forbidden-source attestation

- Future confirmation outcomes accessed: **NO**
- Result-bearing telemetry inspected: **NO**
- Publication objective used: **NO**
- Implementation convenience used: **NO**

## Decision state

```text
PROPOSED — NOT APPROVED
```
