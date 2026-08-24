# D03b–D02 Estimand Compatibility Matrix

No estimand is approved. “Equal-month mean” means D05 produces a per-month
location and D06 gives months equal weight. “Observation-weighted mean” pools
or weights observations by count. “Other” includes probability or distribution
estimands that must be fully specified.

| D03b model | Equal-month mean | Observation-weighted mean | Other estimand family |
|---|---|---|---|
| M1 unsigned fixed-horizon return | COMPATIBLE, but claim is unsigned conditional movement | COMPATIBLE, but changes population weighting | REQUIRES_JOINT_DECISION for quantile/distribution targets |
| M2 direction-aligned fixed-horizon return | COMPATIBLE with directional monthly mean | COMPATIBLE, but weighting changes target | REQUIRES_JOINT_DECISION |
| M3 directional ATR barrier payoff | COMPATIBLE as equal-month mean payoff | COMPATIBLE as occurrence-weighted payoff but changes target | COMPATIBLE for explicitly defined win/loss probabilities; otherwise REQUIRES_JOINT_DECISION |
| M4 normalized/relative return | REQUIRES_JOINT_DECISION because normalization and monthly weighting jointly define unit/population | REQUIRES_JOINT_DECISION | REQUIRES_JOINT_DECISION |

## Claim-semantics tests

- M1: one observation is an unsigned future price move; positive `theta_c`
  means positive approved monthly functional of those moves. **PARTIAL continuity**.
- M2: one observation is a future move aligned with frozen direction; positive
  `theta_c` means positive directional monthly outcome. **PARTIAL continuity**.
- M3: one observation is a bounded directional path payoff; positive `theta_c`
  means positive monthly payoff balance under that exact rule. **STRONG
  continuity only if provenance is proved; otherwise PARTIAL**.
- M4: one observation is a relative/normalized movement; positive `theta_c`
  refers to that transformed unit. **NEW confirmation target unless provenance
  proves continuity**.

No pairing is intrinsically incoherent, but treating one estimand's result as
another's claim would change the scientific question.
