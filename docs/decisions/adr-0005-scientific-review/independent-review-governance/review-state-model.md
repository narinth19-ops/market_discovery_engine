# Independent Review State Model

Canonical states:

`NOT_ASSIGNED -> ASSIGNED_PENDING_INDEPENDENCE_REVIEW -> ELIGIBLE ->
REVIEW_IN_PROGRESS -> DECISION_SUBMITTED -> REVIEW_COMPLETE`

Permitted branches:

- `REVIEW_IN_PROGRESS -> RETURN_FOR_CLARIFICATION -> REVIEW_IN_PROGRESS`;
- `DECISION_SUBMITTED -> DECISION_CHALLENGED -> DECISION_REAFFIRMED`;
- `DECISION_CHALLENGED -> DECISION_REVISED`;
- any affected state -> `REVIEW_INVALIDATED`.

Every transition requires dated evidence and accountable identity. Review
complete means a scientific recommendation exists; it never means an ADR
decision is approved.
