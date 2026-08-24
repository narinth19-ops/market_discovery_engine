# ADR-0005 Governance Approval Blocker Register

This register tracks governance blockers only. It does not resolve, waive, or
approve any blocker.

| blocker_id | related decision | blocker | impact | required resolution | status |
|---|---|---|---|---|---|
| GAB-001 | D01 | Missing Lead Scientific Owner assignment | No accountable integration authority | Complete assignment, conflict disclosure, independence review, and approval record | OPEN |
| GAB-002 | D01 | Missing Scientific Package Owner assignments | No accountable owners for decision packages | Define package boundaries and complete approved assignments | OPEN |
| GAB-003 | D01 | Missing Independent Statistical Reviewer assignment | Scientific decisions cannot receive independent validity review | Assign qualified reviewer and approve independence evidence | OPEN |
| GAB-004 | D01, D32, D33 | Missing quorum model | No authoritative approval threshold | Select and approve quorum, voting, abstention, and recusal-denominator rules | OPEN |
| GAB-005 | D01, D32, D33 | Missing veto finalization | Scientific, custody, exposure, and acceptance veto powers are only proposals | Approve veto holders, triggers, evidence standards, and non-overridable conditions | OPEN |
| GAB-006 | D01, D32, D33 | Missing escalation and deadlock rules | Unresolved objections have no authoritative disposition | Approve escalation path that preserves mandatory vetoes and BLOCKED status | OPEN |
| GAB-007 | D01, D32, D33 | Missing conflict approvals | Role independence and prohibited dual-role compliance are unverified | Complete disclosures, mitigations, recusals, replacements, and approval evidence | OPEN |
| GAB-008 | D32 | Missing Data Custody Authority assignment | Future-input eligibility, provenance, lock, and access have no authority | Assign custody authority and independent custody reviewer under approved separation rules | OPEN |
| GAB-009 | D32 | Missing custody revision and evidence policy | Custody authority cannot determine valid revisions or prove eligibility consistently | Approve revision, access, provenance, identity, and custody evidence requirements | OPEN |
| GAB-010 | D33 | Missing Exposure Authority assignment | No authority owns no-peeking audit, incident handling, or stop-run action | Assign exposure authority and independent audit reviewer | OPEN |
| GAB-011 | D33 | Missing result-bearing classification and audit policy | Unsafe telemetry or access may not be identified consistently | Approve classification, audit evidence, retention, and access-review requirements | OPEN |
| GAB-012 | D33, D25, D35 | Missing exposure invalidation handoff | Exposure incidents cannot be translated into governed scientific consequences | Approve incident referral, review, stop duration, and invalidation-scope authority | BLOCKED |
| GAB-013 | D01, D32, D33 | Missing ADR Acceptance Authority | No authority can formally approve or return governance decisions | Assign acceptance authority and approve its quorum, conflict, and veto obligations | OPEN |
| GAB-014 | D01 | Governance model not approved | Proposed roles and powers have no formal authority | Formally review and approve, reject, or revise the recommended model | OPEN |
| GAB-015 | D01, D32, D33 | Missing owner and reviewer sign-offs | Decision records cannot advance to APPROVED | Obtain written approvals after every dependency and conflict is resolved | BLOCKED |

## Register status

```text
Open blockers: Governance approval remains unavailable
Authority assigned: NO
Governance model approved: NO
Implementation gate: CLOSED
```
