# Meeting 2A.1 — Horizon and stopping decision

Status: **D14 SELECTED**

```text
CONFIRMATION_HORIZON_COMPLETE_MONTHS = 36
```

The family run admits exactly 36 complete eligible UTC calendar months after
the frozen eligibility-start boundary. The observation outcome remains the
separate D03b ten-subsequent-source-bar return; ten bars is not the experiment
horizon.

Thirty-six complete months align with the inferential unit, cover three full
annual cycles, permit temporal-dependence assessment across more than one
cycle, and remain operationally finite. This is a prospective scientific
design decision, not inherited authority from prior planning.

## Stopping rule

- The end boundary is computed before future-data exposure.
- The first admitted month is the first complete eligible UTC calendar month.
- Partial first and last months do not enter the primary family evaluation.
- The horizon never extends because results are unfavorable, few candidates
  confirm, a candidate approaches the support threshold, or observed power is
  disappointing.
- Candidate-specific collection cannot continue beyond the family end.
- Retry or replay may reproduce the same frozen evidence window but cannot add
  selectively acquired evidence.

At the family end, a candidate below the D15 threshold proceeds to the later
`INSUFFICIENT` policy. It does not earn additional collection time.
