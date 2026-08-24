# Post-Review Governance Transition

```text
BLOCKED_BY_INDEPENDENT_ADJUDICATION
  -> INDEPENDENT_REVIEW_COMPLETE
  -> GOVERNANCE_DECISION_PENDING
  -> APPROVED or RETURNED_FOR_REVISION
```

The independent reviewer recommends. Governance accepts, rejects, or returns
the scientific package. Implementation begins only after all scientific and
governance authorities are complete, ADR-0005 is accepted, and the gate is
explicitly opened.

Review completion must not automatically mark D03a or D02–D06 approved. An
invalidated review returns to blocked status with exposure/conflict evidence.
