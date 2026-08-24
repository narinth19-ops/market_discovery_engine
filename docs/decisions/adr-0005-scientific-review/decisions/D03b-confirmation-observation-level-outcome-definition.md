# D03b — Confirmation Observation-Level Outcome Definition

- Decision ID: D03b
- Status: **PROPOSED / BLOCKED_BY_EXPANDED_JOINT_ADJUDICATION**
- Approval: **NONE**

Independent expanded-review protocol state: `NOT_ASSIGNED`. Eligibility and
review have not been assessed or performed.

## Decision question

What canonical numerical quantity does one eligible future observation
contribute after D03a candidate selection and before D05 within-month
aggregation?

## Current authority

Historical repository paths prove multiple meanings of `outcome_value` but do
not prove one generator, parameterization, horizon, direction transformation,
or normalization as canonical for the complete frozen family. ADR-0004 defers
these scientific details and prohibits outcome-driven adaptation.

## Decision-ready model families

- M1 unsigned fixed-horizon price return;
- M2 direction-aligned fixed-horizon price return;
- M3 directional ATR barrier payoff; and
- M4 normalized or relative return.

No option is selected.

Meeting 1E.1 normalized cross-cutting direction and normalization choices away
from incomplete option labels and supplied mathematical definitions. No model
was rejected using empirical performance; the earlier generic “dedicated
contract” label was removed because it was not itself a mathematical object.

## Dependencies

- D03a owns selection and remains `BLOCKED_BY_INDEPENDENT_ADJUDICATION`;
- D02 owns estimand compatibility;
- D04 owns candidate direction;
- D05/D06 own monthly and across-month aggregation;
- D07 owns numeric representation;
- D17 owns missingness consequences;
- D25 owns invalidation scope; and
- outcome-horizon authority must be frozen within or alongside D03b.

Observation horizon is distinct from D14 experiment duration.

## Prohibitions

Do not select using Generation 1 performance, future outcomes, expected
support, desired confirmation count, library defaults, implementation
convenience, speed, or publication preference. Do not encode unavailable or
invalid outcomes as zero without scientific approval.

## Required next action

Meeting 1E.3 completes the expanded reviewer handoff for
`D02/D03b/D04/D05/D06`, including explicit outcome-horizon,
support-population, normalization, claim, and ADR-0004 interpretation branches.
Handoff state: **EXPANDED_JOINT_REVIEW_HANDOFF_READY**. D03b is not approved and
the implementation gate remains closed.
