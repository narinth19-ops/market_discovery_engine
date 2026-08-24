# ADR-0005 Approval Quorum Policy

This document defines quorum options and mandatory approval classes for future
governance resolution. It does not choose an option or grant approval.

## Required approval classes

ADR-0005 acceptance must consider approvals from:

- the Lead Scientific Owner;
- every affected Scientific Package Owner;
- the Independent Statistical Reviewer;
- the Data Custody Authority;
- the Exposure Authority;
- the reproducibility or identity reviewer; and
- the ADR Acceptance Authority.

Attendance does not equal approval. Each mandatory approval must have written
evidence and resolved conflicts.

## Quorum model options

### Option Q1 — Unanimous mandatory-role approval

Every mandatory role must approve.

- **Advantages:** strongest explicit agreement and veto preservation.
- **Risks:** deadlock and key-person dependence.
- **Rejected if:** replacement and deadlock procedures cannot preserve both
  independence and scientific validity.

### Option Q2 — Supermajority plus mandatory independent approvals

A defined supermajority approves, but statistical, custody, and exposure
approvals remain mandatory.

- **Advantages:** reduces general deadlock while preserving control boundaries.
- **Risks:** dissenting scientific-package concerns may be outvoted.
- **Rejected if:** the supermajority can override an unresolved mandatory veto.

### Option Q3 — Majority committee vote

A simple majority approves.

- **Advantages:** administratively simple.
- **Risks:** weakest protection against unresolved scientific objections and
  conflicted voting blocs.
- **Rejected if:** used without independent statistical, custody, and exposure
  approvals or individual decision-owner accountability.

### Option Q4 — Consensus with recorded fallback

The group first seeks consensus; a predefined fallback process applies after
documented independent re-review.

- **Advantages:** encourages reconciliation and preserves objections.
- **Risks:** consensus can become informal pressure; fallback may be ambiguous.
- **Rejected if:** fallback can declare unresolved validity or custody failure
  resolved without evidence.

No quorum option is selected by this policy draft.

## Unanimous versus majority requirements

The final policy must explicitly state:

- which decisions require unanimity;
- which decisions permit majority or supermajority approval;
- the denominator after recusals;
- whether abstention counts toward quorum;
- how absent mandatory authorities are handled;
- how minority objections are preserved; and
- which vetoes remain non-overridable.

Scientific validity, custody integrity, and exposure integrity must not be
reduced to attendance counts alone.

## Mandatory independent approvals

Regardless of the selected quorum model, acceptance should require explicit
written disposition from:

- independent statistical review;
- data custody review;
- exposure-control review; and
- reproducibility/identity review.

An unresolved mandatory veto keeps ADR-0005 `PROPOSED`.

## Scientific decision approval

Before an individual decision becomes `APPROVED`:

1. dependencies must be resolved;
2. the decision record must be complete;
3. the owner must approve;
4. the independent reviewer must approve;
5. coupled-decision owners must review impacts;
6. conflicts and recusals must be resolved; and
7. prohibited-source attestations must be complete.

`APPROVED` does not mean `FROZEN`. Freezing occurs only through accepted ADR
and statistical contract authority.

## Amendment approval rules

The final amendment policy must classify changes as:

- editorial and non-normative;
- normative but pre-freeze;
- scientifically material after contract freeze; or
- scientifically material after future-data lock or execution.

At minimum:

- editorial changes require documented review that identity semantics do not
  change;
- normative changes require affected owner and independent approvals;
- scientifically material changes require a new statistical contract identity;
- post-lock material changes require a new authorized confirmation run; and
- changes to claim, estimand, inference, family architecture, or invalidation
  principles may require a new ADR.

No amendment may be selected using future confirmation outcomes.

## Approval record template

- Quorum model selected:
- Required roles:
- Unanimous decisions:
- Supermajority or majority decisions:
- Mandatory independent approvals:
- Non-overridable vetoes:
- Recusal denominator rule:
- Abstention rule:
- Deadlock process:
- Amendment approval rule:
- Approval authority:
- Independent review:
- Status: OPEN
