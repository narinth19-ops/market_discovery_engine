# Meeting 1B Formal Decision Readiness

- Preparation status: **COMPLETE**
- Scientific decisions approved: **NONE**
- ADR-0005 status changed: **NO**
- Implementation gate: **CLOSED**

## Readiness table

| decision | proposed resolution | remaining blocker | formal-review readiness |
|---|---|---|---|
| OPTION_B_AUTHORITY_MODEL | Dedicated immutable Candidate Semantic Authority with mapping component | Formal approval, field-boundary approval, and independent review | READY_FOR_FORMAL_APPROVAL |
| D03_DECOMPOSITION | Split D03 into D03a selection authority and D03b confirmation outcome definition | Formal decision and registry migration approval | READY_FOR_FORMAL_APPROVAL |
| D03A_OBSERVATION_SELECTION_AUTHORITY | Bind canonical predicates, transformations, conjunction, and selection semantics | Missing accepted SHA-to-historical candidate mapping | BLOCKED_BY_REPOSITORY_EVIDENCE |
| D03B_CONFIRMATION_OUTCOME_DEFINITION | Place response variable and candidate-to-outcome definition under scientific review | Outcome, direction alignment, transformation, and horizon not selected | READY_FOR_SCIENTIFIC_REVIEW |
| D04_DIRECTION_AUTHORITY | Bind family-complete direction values/derivations and provenance | Direction inventory and historical determination rule missing | BLOCKED_BY_REPOSITORY_EVIDENCE |
| SEMANTIC_IDENTITY_BINDING | Preserve existing candidate IDs and add semantic-authority-set binding | Formal architecture and version-policy approval | READY_FOR_FORMAL_APPROVAL |
| MANIFEST_TO_SEMANTIC_MAPPING | Exact one-to-one 374-member immutable mapping | Accepted mapping evidence not identified | BLOCKED_BY_REPOSITORY_EVIDENCE |

## Proposed decision-matrix changes after approval

These changes are proposed and not applied:

```text
D03:
  title: Observation-Level Candidate Outcome [historical parent]
  status: DECOMPOSED
  children: D03a, D03b

D03a:
  title: Candidate Observation Selection Authority
  dependencies:
    - frozen manifest authority
    - candidate semantic authority
    - manifest-to-semantic mapping
  initial status: BLOCKED_BY_REPOSITORY_EVIDENCE

D03b:
  title: Confirmation Observation-Level Outcome Definition
  dependencies:
    - D03a
    - D04
    - outcome/horizon scientific review
  initial status: READY_FOR_SCIENTIFIC_REVIEW

D04:
  title: Candidate Direction Canonical Authority
  added dependencies:
    - candidate semantic authority
    - historical direction provenance
    - manifest-to-semantic mapping
  status: BLOCKED_BY_REPOSITORY_EVIDENCE
```

Additional dependency updates would be required for D02, D05, D06, D09, D14,
D27–D31. The existing registry and historical D03 documents must remain
unchanged until decomposition is explicitly approved.

## Formal approval questions

1. Approve Option B as the canonical Candidate Semantic Authority architecture?
2. Approve an immutable manifest-to-historical semantic mapping requirement?
3. Approve additive semantic authority binding instead of changing historical
   candidate identities?
4. Approve decomposition of D03 into D03a and D03b?
5. Approve the proposed boundary between candidate observation selection and
   confirmation outcome definition?
6. Approve the interpretation that ADR-0004 preserves an established direction
   but does not itself supply missing direction values or derivations?
7. Approve the requirement that the statistical contract bind the complete
   semantic-authority set?
8. Approve retention of D03 as historical decision lineage after decomposition?
9. Approve fail-closed behavior when the 374-member mapping or direction
   inventory cannot be completed before future-data exposure?

No answer is assumed.

## Final status

```text
Option B formal analysis:              COMPLETE
Manifest-to-semantic mapping contract: PREPARED
D03 decomposition:                     PROPOSED / NOT APPROVED
D04 direction authority:               PREPARED FOR FORMAL REVIEW
Additive semantic identity binding:    RECOMMENDED / NOT APPROVED
Formal approval questions:             PREPARED
Scientific decisions approved:         NONE
ADR-0005 status changed:               NO
Future confirmation outcomes accessed: NO
Implementation gate:                   CLOSED
```
