# ADR-0005 Scientific Review Workspace

This workspace coordinates scientific review for **ADR-0005: Independent
Confirmation Statistical Evaluation Contract**.

## Current scope

- Current governance mode: **SOLO RESEARCH — PRE-EXECUTION METHOD FREEZE**
- External review: **OPTIONAL**
- Implementation gate: **CLOSED — SCIENTIFIC DECISIONS OUTSTANDING**
- Independent confirmation: **DATA + METHOD INDEPENDENCE FROM DISCOVERY OUTCOMES**
- Not claimed: **EXTERNAL HUMAN REVIEW**

The normative scope correction is recorded in
`solo-research-scope-correction.md`. Earlier mandatory-review documents remain
historical stronger-governance proposals, not the current critical path.

## Authority status

- ADR status: **PROPOSED — Scientific Decisions Outstanding**
- Architecture review: **COMPLETE**
- Scientific review: **NOT COMPLETE**
- Implementation gate: **CLOSED**
- Confirmation execution: **PROHIBITED**

## Dependency chain

```text
Frozen Candidate Manifest
        ↓
Future Input Custody
        ↓
Confirmation Run Identity
        ↓
Monthly Evidence
        ↓
Candidate Evidence
        ↓
Candidate Statistical Evaluation
        ↓
Complete Family Evaluation
        ↓
Holm Family Decision
        ↓
Candidate Decision
        ↓
Assessment Projection
```

`ConfirmationAssessmentRecord` is a downstream identity carrier. It has no
authority to calculate statistics or p-values, apply Holm, or originate a
disposition.

## Workspace purpose

This workspace records:

- decision ownership and dependencies;
- scientific review meetings;
- evidence and rejected alternatives;
- independent approvals;
- identity impacts; and
- final ADR acceptance evidence.

It does not authorize statistical implementation or execution.

## Future-outcome prohibition

Future confirmation outcomes and result-bearing intermediate information MUST
NOT appear anywhere in this workspace. This includes effects, p-values,
rankings, partial support counts, threshold indicators, and dispositions.

## Authority rules

A statement in meeting notes is not an authoritative scientific decision. A
decision becomes authoritative only when:

1. its dependencies are resolved;
2. a complete decision record exists;
3. prohibited decision sources are verified absent;
4. its scientific owner approves it;
5. the owner records required adversarial/mathematical review evidence before
   exposure, with external human review optional; and
6. ADR-0005 incorporates the decision normatively.

`APPROVED` decisions become `FROZEN` only after ADR-0005 is accepted and the
statistical contract identity binds them. Implementation remains prohibited
until the implementation gate is explicitly opened.

## Contents

- `decision-owner-registry.md`
- `scientific-review-meeting-agenda.md`
- `adr-0005-approval-checklist.md`
- `decision-record-template.md`
- `decisions/`
