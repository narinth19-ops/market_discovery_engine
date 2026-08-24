# ADR-0005 Formal Governance Approval Packet

## Purpose

This packet prepares D01, D32, and D33 for a future formal governance approval
process. It consolidates the recommended governance direction, required roles,
approval sequence, veto conditions, prerequisites, and blockers.

This packet does not assign an authority, approve a governance model, resolve a
decision, change ADR-0005 status, or authorize scientific or implementation
work.

## Current ADR-0005 authority state

```text
ADR-0005:                  PROPOSED — Scientific Decisions Outstanding
Architecture review:       COMPLETE
Governance documentation:  COMPLETE
Governance approval:       NOT GRANTED
Scientific review:         NOT STARTED
Implementation gate:       CLOSED
Confirmation execution:    PROHIBITED
```

## Governance recommendation

The governance direction recommended for formal consideration is:

```text
Hybrid Accountable-Owner Model
with Separation-of-Duties safeguards
```

The recommendation combines package-level accountability and one integration
role with independent statistical review, future-data custody, exposure audit,
and ADR acceptance controls.

This recommendation remains non-authoritative until the formal approval
requirements in this packet are satisfied.

## Decision status

| Decision | Subject | Status | Authority assigned | Approved |
|---|---|---|---|---|
| D01 | Scientific governance and ownership | PROPOSED / IN_REVIEW | NO | NO |
| D32 | Future-data custody authority | PROPOSED / IN_REVIEW | NO | NO |
| D33 | Exposure-ledger authority | PROPOSED / IN_REVIEW | NO | NO |

## Required approval roles

### Lead Scientific Owner

Integrates the complete scientific contract, preserves ADR-0004 authority, and
coordinates coupled decision packages. This role cannot self-approve or
override unresolved mandatory vetoes.

### Scientific Package Owners

Own explicitly assigned scientific decisions, evidence, assumptions,
alternatives, risks, dependencies, and validation requirements. Each package
requires independent review.

### Independent Statistical Reviewer

Reviews candidate-level and family-level scientific validity, prohibited-source
compliance, and validation evidence. This role must remain independent of sole
decision and implementation ownership.

### Data Custody Authority

Controls future-data eligibility, provenance, revision state, lock evidence,
access, and future-input identity from a custody perspective. Data modification
and sole eligibility approval must remain separated.

### Exposure Authority

Owns result-bearing access classification, exposure-ledger governance, audit,
incident investigation, and proposed stop-run or stop-release authority. This
role must remain independent of sole system operation and incident subject
roles.

### ADR Acceptance Authority

Verifies approvals, conflicts, recusals, attestations, veto clearance, and
acceptance criteria. It may accept, reject, or return the ADR, but cannot turn
unresolved scientific, custody, or exposure invalidity into approval.

## Approval sequence

```text
1. Select governance model for formal consideration
        ↓
2. Finalize role boundaries and prohibited powers
        ↓
3. Finalize quorum, veto, escalation, and recusal rules
        ↓
4. Assign proposed authorities and independent reviewers
        ↓
5. Complete disclosures, independence review, and mitigations
        ↓
6. Review D01, D32, and D33 decision records
        ↓
7. Obtain mandatory role and reviewer sign-offs
        ↓
8. Resolve or retain every veto and objection
        ↓
9. ADR Acceptance Authority records determination
        ↓
10. Update decision states only if approval is granted
```

No later step may cure a missing prerequisite from an earlier step without a
documented return and re-review.

## Veto conditions

### Scientific validity veto

Triggered by an invalid or undefined estimand-method relationship, unsupported
assumptions, invalid p-values, invalid multiplicity, incomplete validation, or
use of prohibited decision sources.

Unresolved scientific invalidity cannot be overridden by schedule,
implementation availability, majority preference, or publication goals.

### Custody veto

Triggered by unverifiable eligibility, availability, provenance, immutability,
revision state, access, input identity, or future-data lock.

Unresolved eligibility or provenance failure cannot be waived into a valid
independent-confirmation run.

### Exposure veto

Triggered by suspected peeking, unsafe telemetry, unauthorized result-bearing
access, missing or altered audit evidence, or inability to complete a
no-peeking attestation.

Execution and release remain stopped while exposure integrity is unresolved.

### Acceptance veto

Triggered by incomplete decisions, missing mandatory approvals, unresolved
conflicts, active mandatory vetoes, incomplete attestations, or unsatisfied
acceptance criteria.

ADR-0005 remains `PROPOSED` while an acceptance veto is active.

## Approval prerequisites

- governance model formally reviewed;
- exact role boundaries approved;
- prohibited dual roles approved;
- quorum and voting model approved;
- mandatory approvals and vetoes finalized;
- escalation and deadlock handling finalized;
- recusal and replacement rules finalized;
- authorities and reviewers assigned;
- qualifications and independence verified;
- conflict disclosures and mitigations approved;
- D01, D32, and D33 records independently reviewed;
- custody and exposure separation demonstrated;
- prohibited-source attestations completed; and
- formal acceptance evidence recorded.

## Remaining blockers

1. Governance model is recommended but not approved.
2. No Lead Scientific Owner is assigned.
3. No Scientific Package Owners are assigned.
4. No Independent Statistical Reviewer is assigned.
5. No Data Custody Authority or independent custody reviewer is assigned.
6. No Exposure Authority or independent audit reviewer is assigned.
7. No ADR Acceptance Authority is assigned.
8. Quorum and mandatory approval rules are unresolved.
9. Veto boundaries are proposed but not finalized.
10. Escalation and deadlock behavior are proposed but not finalized.
11. Conflict disclosures, recusals, and mitigations are absent.
12. Custody revision and evidence policies remain unresolved.
13. Exposure classification and invalidation handoff remain unresolved.
14. No formal sign-off evidence exists.

## Authority statement

**No authority assigned and no approval granted**

The implementation gate remains closed. This packet must not be interpreted as
permission to start Meeting 1 scientific decisions or statistical
implementation.
