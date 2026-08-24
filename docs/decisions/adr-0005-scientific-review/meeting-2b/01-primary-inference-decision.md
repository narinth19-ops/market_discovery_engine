# Meeting 2B — Primary inference decision

Decision: **PRIMARY_SELF_NORMALIZED**

Scientific status: **SCIENTIFICALLY_SELECTED_PENDING_D37**

The primary candidate-level method is a tuning-free self-normalized test of the
mean estimating equation on the complete 36-month calendar lattice. It targets
the selected supported-month mean, permits short-range serial dependence and
heteroskedasticity under D10, preserves unsupported calendar gaps, and avoids
candidate-outcome selection of a HAC bandwidth or bootstrap block length.

## Reassessment

- **HAC:** targets the correct mean but is rejected as primary because 24–36
  months provide a noisy long-run-variance estimate, kernel/bandwidth choices
  add nuisance authority, irregular gaps complicate lag construction, and a
  normal tail approximation is fragile near `0.05/374`. It may be a
  non-decision-bearing sensitivity.
- **Block bootstrap:** scientifically coherent but rejected as primary because
  calendar gaps require a joint support/outcome resampling model or
  segment-specific blocks, block length is influential with 24–36 months, and
  extreme-tail Monte Carlo resolution creates a large additional contract.
- **Self-normalization:** selected because its reference law is pivotal under
  the frozen functional central-limit envelope, its statistic is defined on the
  original calendar lattice, and it has no fitted bandwidth, block length,
  resample count or random seed.

Selection is not final authority. D37 must establish outcome-independent
small-sample and extreme-tail calibration under the entire declared envelope.
Failure blocks or revises the method before exposure; it cannot be excused by
power.
