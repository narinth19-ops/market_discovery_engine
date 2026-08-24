# Reviewer Eligibility Workflow

No stage may be skipped:

```text
CANDIDATE_IDENTIFIED
  -> SCREENING_SENT
  -> DISCLOSURE_RECEIVED
  -> ELIGIBILITY_REVIEW
  -> ELIGIBLE | INELIGIBLE | NEEDS_MITIGATION
  -> APPOINTMENT_RECORDED
  -> MATERIAL_MANIFEST_SEALED
  -> REVIEW_PACKET_RELEASED
```

`NEEDS_MITIGATION` returns to eligibility review after mitigation evidence.
Future-outcome access is disqualifying and cannot be mitigated for that review.
Only an `ELIGIBLE` determination with independence approval permits
appointment. Track assignment precedes manifest sealing, and no reviewer
decision form is prefilled.

Current state: no candidate identified.
