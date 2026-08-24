# ADR-0005 Governance Approval Gap Analysis

This analysis records missing governance requirements. It does not close a
gap, assign an authority, or approve a decision.

| gap_id | decision | missing requirement | impact | resolution |
|---|---|---|---|---|
| GAG-001 | D01 | Lead Scientific Owner assignment | No accountable integration owner exists | Assign under approved conflict, independence, and sign-off process |
| GAG-002 | D01 | Scientific Package Owner assignments | Decision packages lack accountable owners | Define package boundaries and complete approved assignments |
| GAG-003 | D01 | Independent Statistical Reviewer assignment | Scientific validity cannot receive independent approval or veto | Assign a qualified reviewer and validate independence |
| GAG-004 | D32 | Data Custody Authority assignment | Future-data eligibility, provenance, lock, and access lack authority | Assign custody authority under approved separation rules |
| GAG-005 | D32 | Independent custody reviewer assignment | Custody decisions cannot be independently verified | Assign reviewer independent of data modification and sole eligibility approval |
| GAG-006 | D33 | Exposure Authority assignment | No-peeking, exposure audit, and stop-run responsibilities lack authority | Assign exposure authority under approved separation rules |
| GAG-007 | D33 | Independent exposure audit reviewer assignment | Exposure controls and incidents cannot be independently reviewed | Assign reviewer independent of execution operation and incident subjects |
| GAG-008 | D01, D32, D33 | ADR Acceptance Authority assignment | No authority can formally accept, reject, or return governance decisions | Assign acceptance authority under finalized quorum and recusal policy |
| GAG-009 | D01, D32, D33 | Approval evidence | Decision records cannot advance beyond PROPOSED / IN_REVIEW | Obtain written owner, reviewer, and acceptance sign-offs after dependencies resolve |
| GAG-010 | D01 | Quorum decision | Approval threshold, recusal denominator, abstention, and mandatory roles are undefined | Select and approve a quorum model and voting rules |
| GAG-011 | D01, D32, D33 | Veto finalization | Proposed scientific, custody, exposure, and acceptance vetoes are not operational | Approve holders, triggers, evidence standards, scope, and non-overridable conditions |
| GAG-012 | D01, D32, D33 | Escalation owner | Disagreement and deadlock have no accountable resolution path | Assign escalation authority and approve a path that preserves mandatory vetoes |
| GAG-013 | D01, D32, D33 | Conflict-review authority and evidence | Independence and prohibited dual-role compliance cannot be established | Assign conflict reviewer and complete disclosures, mitigations, and recusals |
| GAG-014 | D32 | Revision and custody evidence policy | Custodian cannot consistently classify revisions or prove input eligibility | Approve revision, provenance, access, immutability, and identity evidence requirements |
| GAG-015 | D33 | Result-bearing classification and audit policy | Unsafe access or telemetry may not be classified consistently | Approve classification, audit, retention, and access-review requirements |
| GAG-016 | D33, D25, D35 | Invalidation escalation handoff | Exposure incidents lack governed scientific consequence routing | Approve incident referral, review roles, stop duration, and invalidation authority |

## Gap status

```text
Gaps resolved:               NONE
Authority assigned:          NO
Governance approved:         NO
D01/D32/D33 resolved:        NO
Scientific decisions:        NONE
Implementation gate:         CLOSED
```
