# D01 — Scientific Governance and Ownership

## Metadata

- Decision ID: `D01`
- Status: **PROPOSED — SOLO-RESEARCH GOVERNANCE REVISION**
- Registry state: `IN_REVIEW`
- Authority assigned: **NO**
- Related meeting: Meeting 0 — Governance and Authority Assignment
- ADR status changed: **NO**

## Decision question

What governance structure should own, independently review, integrate, and
approve ADR-0005 scientific decisions while preserving custody and exposure
separation?

## Current scope correction

The current proposed model is **SOLO RESEARCH GOVERNANCE WITH PRE-EXECUTION
METHOD FREEZE**. The owner may hold the accountable scientific and acceptance
roles. External review and separate human custody/exposure roles are optional.
Data/method independence, immutable provenance, no peeking, fail-closed
verification, and truthful claim language remain mandatory.

The stronger hybrid/separation model below is retained as a **HISTORICAL
STRONGER-GOVERNANCE PROPOSAL**, not the current mandatory critical path.

## Recommended model

The model historically recommended for formal consideration was:

```text
Hybrid Accountable-Owner Model
with Separation-of-Duties safeguards
```

This recommendation is not an approval and grants no authority.

The proposed structure combines:

- one accountable scientific integration role;
- accountable owners for defined scientific decision packages;
- independent statistical review;
- independent future-data custody control;
- independent exposure prevention and audit; and
- a separately defined ADR acceptance authority.

## Alternatives considered

### Single accountable scientific owner

Provides clear end-to-end accountability but concentrates scientific power and
does not inherently separate custody, exposure, or independent review.

### Decision-package ownership

Provides specialist ownership but requires an integration authority and joint
approval for mathematically coupled decisions.

### Scientific review committee

Provides broad challenge but can diffuse individual accountability. Committee
membership does not automatically constitute independent review.

### Pure separation of duties

Provides strong custody, exposure, and review independence but does not by
itself provide scientific integration and may create unresolved deadlocks.

No alternative is formally rejected or approved by this record.

## Governance responsibilities

### Lead Scientific Owner

- integrate the complete scientific contract;
- identify cross-package inconsistencies;
- preserve ADR-0004 authority;
- require complete decision and evidence records; and
- present the integrated contract for independent review.

The role must not self-approve, override unresolved mandatory vetoes, or
control future-data eligibility and exposure adjudication unilaterally.

### Scientific Package Owners

- own explicitly assigned decisions;
- record assumptions, options, evidence, risks, and rejected alternatives;
- coordinate coupled decisions; and
- submit decisions for independent review.

Package ownership does not grant independent approval authority over the same
decision.

### Independent Statistical Reviewer

- review estimand, inference, dependence, p-value, multiplicity, disposition,
  and validation validity;
- challenge prohibited-source contamination;
- record objections; and
- exercise an approved scientific-validity veto.

The reviewer must not solely review their own decision or implementation.

### Data Custody Authority

- verify eligibility, availability, provenance, revisions, and input identity;
- govern the future-data lock and access controls; and
- stop execution when custody validity cannot be established.

This authority must remain separate from unilateral scientific selection and
data-modification approval.

### Exposure Authority

- govern result-bearing access classification and the exposure ledger;
- audit access and investigate suspected peeking; and
- stop execution or release while exposure integrity is unresolved.

This authority must not solely audit systems it operates or adjudicate its own
incident.

### ADR Acceptance Authority

- verify decision completeness, approvals, conflicts, and attestations;
- preserve objections;
- accept, reject, or return ADR-0005; and
- explicitly control the implementation gate.

Acceptance authority must not convert unresolved scientific, custody, or
exposure invalidity into approval.

## Approval requirements

- governance model formally selected;
- role boundaries and prohibited powers approved;
- named owners and independent reviewers assigned later through approved
  assignment records;
- conflict disclosures and recusal rules completed;
- quorum model approved;
- mandatory approvals and vetoes approved;
- disagreement and deadlock escalation approved;
- coupled-decision approval rules approved; and
- governance decision independently reviewed.

## Remaining blockers

- no governance model is approved;
- no authority or reviewer is assigned;
- acceptance quorum is unresolved;
- non-overridable veto boundaries are not approved;
- deadlock resolution is not approved;
- recusal replacement authority is not assigned; and
- final governance approval evidence is absent.

## Forbidden-source attestation

- Generation 1 outcomes used: **NO**
- Future confirmation outcomes accessed: **NO**
- Candidate rankings used: **NO**
- Desired confirmation count used: **NO**
- Publication objectives used: **NO**
- Implementation convenience used: **NO**

## Decision state

```text
PROPOSED — NOT APPROVED
```
