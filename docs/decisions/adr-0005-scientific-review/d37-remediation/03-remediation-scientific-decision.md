# D37 remediation scientific decision

Status: **BOUNDED_SYNTHETIC_BAKEOFF_REQUIRED**

## Decision

Evidence is insufficient to select a replacement primary architecture without
outcome-independent synthetic comparison. Freeze a two-candidate bakeoff:

1. R1 deterministic small-b Bartlett HAC with the frozen bandwidth rule;
2. R2 Bartlett fixed-b HAC at b=1 with a certified nonstandard reference law.

This is not an implementation or calibration authorization. The next
milestone must preregister the bakeoff implementation contracts, reference-law
certification gate, compute budget, identities, and RED tests before code.

## Status consequences

- failed self-normalized method: `REJECTED_AS_PRIMARY_BY_D37_LEVEL1`;
- D09: `REMEDIATION_IN_REVIEW`;
- D11: `REMEDIATION_IN_REVIEW`;
- D12: `NOT_APPLICABLE` because neither surviving candidate resamples;
- D13: `NOT_APPLICABLE` for production inference; validation-only RNG remains
  governed by D37 diagnostic identities;
- D37 Level 2: `BLOCKED`;
- confirmation implementation gate: `CLOSED`.

The scientific target, D10, D14, D15, D16, family, multiplicity procedure, and
claim boundary are unchanged. The scientific protocol changes only by
rejecting the prior D09/D11 primary authority and freezing a bounded remediation
comparison. No replacement is `SELECTED_PENDING_D37` yet.

Generation-1 performance used: **NO**. Future confirmation outcomes accessed:
**NO**. Optional stopping or arbitrary method search: **NO**.
