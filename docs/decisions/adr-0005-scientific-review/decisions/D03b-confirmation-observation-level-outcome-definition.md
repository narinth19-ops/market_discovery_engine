# D03b — Confirmation Observation-Level Outcome Definition

- Decision ID: D03b
- Status: **SELECTED / FORMAL_APPROVAL_PENDING**
- Approval: **NONE**

The earlier independent expanded-review protocol remained `NOT_ASSIGNED` and
was superseded by the authorized Meeting 1G solo-research adjudication. No
external-review approval is implied.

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

At the Meeting 1E.1 historical checkpoint no option was selected. Meeting 1G
now records the selection below.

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

## Meeting 1G solo-research decision

Select the unscaled ten-canonical-source-bar simple close return:

```text
y_(c,i) = (P_i^10 - P_i^0) / P_i^0.
```

`P_i^0` is the close on the eligible observation row and `P_i^10` is the
close of the tenth subsequent canonical source bar. Transaction costs are
excluded. Overlap is permitted and recorded. A missing endpoint is
`UNAVAILABLE`; non-finite/non-positive prices, duplicate identity or
unverifiable ordering are `INVALID`; exact zero is valid. Source custody is
D32-owned and numeric encoding is D07-owned. Formal approval remains pending.

## Prohibitions

Do not select using Generation 1 performance, future outcomes, expected
support, desired confirmation count, library defaults, implementation
convenience, speed, or publication preference. Do not encode unavailable or
invalid outcomes as zero without scientific approval.

## Historical next-action record

Meeting 1E.3 completes the expanded reviewer handoff for
`D02/D03b/D04/D05/D06`, including explicit outcome-horizon,
support-population, normalization, claim, and ADR-0004 interpretation branches.
Handoff state was **EXPANDED_JOINT_REVIEW_HANDOFF_READY**. Meeting 1G supersedes
that procedural handoff; formal approval is still pending and the implementation
gate remains closed.
