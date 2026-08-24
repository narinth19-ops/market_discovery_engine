# ADR-0005 Governance Role Separation Matrix

## Classification vocabulary

- **A** — MUST BE INDEPENDENT PERSON OR EXTERNAL AUTHORITY
- **B** — MAY BE SAME PERSON WITH TECHNICAL/PROCEDURAL SEPARATION
- **C** — MAY BE COMBINED WITHOUT MATERIAL SCIENTIFIC RISK
- **D** — ROLE MAY BE REPLACED BY AN AUTOMATED/IMMUTABLE CONTROL
- **E** — CANNOT YET BE DETERMINED

Classifications are feasibility recommendations only. They do not approve a
model or assign authority.

## Role matrix

| Role | Classification | Required phase of independence | Primary threat | Automation substitution | Residual claim risk |
|---|---|---|---|---|---|
| Lead Scientific Owner | C | Integration before contract freeze | Unowned or inconsistent contract | Records and dependency checks assist | Author bias requires external method review |
| Scientific Package Owners | C | Package coordination before freeze | Inconsistent coupled decisions | Decision records assist | One researcher controls all options |
| Independent Statistical Reviewer | A | Before future-data exposure | Invalid or self-serving method selection | Cannot replace scientific judgment | Post-hoc review cannot restore independence |
| Future-Data Custody Authority | B | Before lock and during execution | Early access, substitution, revisions | Strong cryptographic and quarantine controls | Side-channel or unlogged access |
| Independent Custody Reviewer | D | Before execution/claim verification | Self-attested custody | Immutable external evidence can replace continuous reviewer | Control design may omit off-system access |
| Exposure Authority | B | During execution through family sealing | Peeking and selective retry/release | Sealed execution and immutable logs mitigate | Privileged operator side channels |
| Independent Audit Reviewer | D | During execution evidence; review before claim | Mutable or suppressed audit history | Append-only evidence and deterministic replay | Unrecorded events remain possible |
| ADR Acceptance Authority | B | Before status/gate change | Premature self-approval | Machine-checkable mandatory evidence mitigates | Ambiguous criteria may be self-interpreted |

## Combination matrix

| Combined roles | Feasibility | Mandatory safeguard |
|---|---|---|
| Lead Scientific Owner + Package Owners | Permitted under C | Complete external review of integrated contract before exposure |
| Lead Scientific Owner + ADR Acceptance Authority | Conditional under B | Cannot waive external review or failed custody/exposure gates |
| Lead Scientific Owner + Independent Statistical Reviewer | Prohibited for minimum model | Real external reviewer required |
| Researcher + Future-Data Custody Authority | Conditional under B | Immutable lock, external time evidence, quarantine, and auditable access |
| Data modifier + sole eligibility approver | Not defensible without independent control | Automated independent verification or external custody review |
| Researcher + Exposure Authority | Conditional under B | Sealed execution, suppression, least privilege, immutable exposure evidence |
| Execution operator + sole mutable-log auditor | Not defensible | Immutable/externally anchored audit control |
| Exposure incident subject + incident adjudicator | Not defensible | Separate or mechanically governed incident review |

## Control requirements by phase

### Before method selection

- forbidden-source declarations;
- complete decision records;
- explicit mathematical dependencies; and
- no access to future outcomes.

Technical controls cannot independently validate the scientific method.

### Before future-data exposure

- real independent statistical review;
- resolved objections;
- immutable preregistration;
- statistical contract identity freeze;
- candidate direction freeze;
- fixed horizon and rerun rules; and
- externally verifiable freeze time.

This is the mandatory personnel-independence point under Model S2.

### During execution

- future-input cryptographic identity;
- quarantine and least-privilege access;
- sealed deterministic execution;
- suppression before complete-family sealing;
- immutable access and exposure ledger;
- no discretionary candidate-specific retries; and
- fail-closed identity and incident gates.

These controls may substitute for separate operational personnel only if they
are independently verifiable.

### Before claim or publication

- family and run identities sealed;
- exposure and custody evidence verified;
- deterministic reproduction completed;
- contract-to-result lineage verified;
- incidents resolved under approved policy; and
- claim wording restricted to the accepted confirmation boundary.

Independent post-hoc reproduction strengthens implementation credibility but
does not substitute for pre-exposure statistical review.

## External-role requirement

Under the recommended minimum Model S2:

| External role | Required | Timing | Reason |
|---|---|---|---|
| Independent Statistical Reviewer | YES | Before future-data exposure | Scientific validity cannot be established by immutable automation alone |
| Independent Data Custodian | Conditional | Before eligibility lock | Required if custody/exposure controls are not independently verifiable |
| Independent Audit Reviewer | Conditional | Before claim/publication | Required if immutable audit controls cannot establish integrity |
| Separate ADR Acceptance Person | NO by itself | Before ADR status change | May be procedural if mandatory external review and technical gates cannot be overridden |

## Model conclusion

```text
MINIMUM DEFENSIBLE GOVERNANCE MODEL:
MODEL S2 — Single Researcher + Pre-execution Independent Statistical Review
```

Conditional escalation rule:

```text
If custody or exposure integrity depends only on unverifiable self-attestation,
MODEL S3 becomes the minimum defensible model.
```

## Decision status

```text
Classification review:       COMPLETE
Classification approved:     NO
D01/D32/D33 approved:         NO
Authority assigned:          NO
Scientific decisions:        NONE
Implementation gate:         CLOSED
```
