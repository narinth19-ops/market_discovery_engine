# ADR-0005 Authority Assignment Framework

This framework defines proposed role boundaries for governance review. It does
not assign a person, approve a governance model, or grant authority.

## Lead Scientific Owner

### Responsibilities

- integrate the complete ADR-0005 scientific contract;
- identify cross-package inconsistencies and unresolved dependencies;
- ensure ADR-0004 authority remains preserved;
- require complete decision records and prohibited-source attestations; and
- present the integrated contract for independent review.

### Prohibited powers

- self-approve the integrated scientific contract;
- override an unresolved scientific-validity, custody, or exposure veto;
- select methods from implementation convenience or prohibited outcomes;
- modify or approve future data unilaterally; or
- act as sole exposure auditor for systems under their control.

### Independence requirements

The role must be separate from sole independent statistical review, sole data
custody approval, and sole exposure adjudication. Conflicts and future-data
access must be disclosed.

### Approval dependencies

- package-owner approvals;
- independent statistical approval;
- custody-integrity approval;
- exposure-control approval; and
- ADR acceptance authority review.

## Scientific Package Owners

### Responsibilities

- own explicitly assigned scientific decisions;
- record options, evidence, assumptions, risks, and rejected alternatives;
- coordinate mathematically coupled decisions;
- define validation requirements; and
- submit decisions for independent review.

### Prohibited powers

- approve their own decision without independent review;
- redefine another package's normative semantics unilaterally;
- use future outcomes, rankings, desired confirmation counts, publication
  objectives, or implementation convenience; or
- bypass unresolved dependencies.

### Independence requirements

Each package must have an independent reviewer. Package owners with relevant
Generation 1, implementation, publication, or data-access roles must disclose
them and follow approved mitigations.

### Approval dependencies

- all upstream decision dependencies resolved;
- coupled-package owners consulted;
- independent reviewer approval; and
- lead-owner integration review.

## Independent Statistical Reviewer

### Responsibilities

- evaluate estimand, inference, dependence, p-value, multiplicity, and
  disposition validity;
- challenge assumptions and prohibited-source contamination;
- review validation evidence and reference vectors;
- record objections and approval rationale; and
- exercise the scientific-validity veto when required.

### Prohibited powers

- author and solely review the same scientific decision or implementation;
- resolve decisions through unrecorded preferences;
- access future outcomes while OPEN decisions remain under review; or
- waive invalid candidate-level p-values because Holm is applied downstream.

### Independence requirements

The reviewer must be independent of the decision's approval chain and disclose
implementation, Generation 1, publication, and data-access involvement.

### Approval dependencies

- complete decision records;
- mathematical and algorithmic specification;
- validation evidence;
- forbidden-source attestation; and
- resolved conflicts or documented recusal.

## Data Custody Authority

### Responsibilities

- verify eligibility cutoff, availability time, provenance, and revision state;
- control future-data access and eligibility lock;
- authorize the canonical future-input identity from a custody perspective;
- retain custody and access evidence; and
- stop execution when eligibility or custody cannot be established.

### Prohibited powers

- solely approve data they modified;
- select scientific methods, thresholds, or dispositions;
- waive unresolved provenance or eligibility failures; or
- use outcome observations to select, extend, truncate, or replace input data.

### Independence requirements

Data modification and eligibility approval require separation. Custody must be
independent of unilateral scientific, execution, and publication control.

### Approval dependencies

- accepted eligibility and revision policies;
- independent custody review;
- complete provenance and access evidence; and
- approved conflict mitigation.

## Exposure Authority

### Responsibilities

- govern the exposure ledger and result-bearing access classification;
- approve safe operational telemetry;
- audit access and investigate suspected peeking;
- issue stop-run or stop-release instructions; and
- refer incidents to the approved invalidation authority.

### Prohibited powers

- solely audit systems they operate;
- adjudicate an incident in which they are the subject;
- define statistical invalidation consequences unilaterally; or
- delete, rewrite, or suppress exposure evidence.

### Independence requirements

Exposure audit must be separate from unilateral evaluation execution,
publication control, custody modification, and incident-subject roles.

### Approval dependencies

- approved no-peeking classification;
- immutable audit expectations;
- independent audit review; and
- approved escalation and invalidation handoff.

## ADR Acceptance Authority

### Responsibilities

- verify that required decisions and independent approvals are complete;
- verify conflicts, recusals, and prohibited-source attestations;
- preserve recorded objections;
- accept, reject, or return ADR-0005 for revision; and
- explicitly control whether the implementation gate may open.

### Prohibited powers

- convert unresolved scientific invalidity into acceptance;
- override unresolved custody or exposure integrity failures;
- treat quorum attendance as scientific evidence; or
- grant execution authority before contract freeze and future-data lock.

### Independence requirements

The acceptance authority must include or require independent scientific,
custody, and exposure approvals. Conflicted members must recuse.

### Approval dependencies

- every blocking decision resolved;
- all mandatory vetoes cleared;
- acceptance checklist complete;
- named owner and reviewer sign-offs; and
- explicit implementation-gate decision.

## Assignment status

```text
Lead Scientific Owner:             UNASSIGNED
Scientific Package Owners:         UNASSIGNED
Independent Statistical Reviewer:  UNASSIGNED
Data Custody Authority:             UNASSIGNED
Exposure Authority:                 UNASSIGNED
ADR Acceptance Authority:           UNASSIGNED
```
