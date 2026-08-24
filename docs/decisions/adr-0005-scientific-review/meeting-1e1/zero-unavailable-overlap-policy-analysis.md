# Zero, Unavailable, Invalid, and Overlap Policy Analysis

## Outcome states

Sign categories are descriptive consequences of a chosen numeric outcome, not
separate scientific dispositions.

| State | Numeric value? | Enters D05? | Support consequence | Delegation |
|---|---|---|---|---|
| VALID_POSITIVE | finite value `> 0` | yes | counts as valid evidence subject to support policy | D05/D06 |
| VALID_ZERO | exact valid zero | yes | counts as valid evidence unless separately approved otherwise | D05/D06; D07 preserves exact zero |
| VALID_NEGATIVE | finite value `< 0` | yes | counts as valid evidence subject to support policy | D05/D06 |
| UNAVAILABLE | none | no numeric aggregation | D17 decides missingness/support consequence | D17 |
| INVALID | none | no | D25 decides candidate/month/run invalidation scope | D25 |

`UNAVAILABLE` and `INVALID` must never become zero. M3 timeout zero is valid
only if the frozen barrier contract defines timeout as numerical payoff zero;
an incomplete path is not automatically timeout.

## Overlapping outcomes

Historical per-event generators can produce overlapping measurement windows;
the reviewed observation and validation paths do not de-overlap them. Overlap
does not change the formula for an individual `y_ci`, but it creates dependence
and can cause repeated future bars to influence multiple outcomes.

D03b should record window start/end and must not silently delete overlapping
observations. De-overlapping would alter D03a-selected evidence and requires a
separate scientific selection rule. Unless such a rule is approved, preserve
eligible outcomes and require D09/D10 inference/dependence authority to model
the resulting dependence.

State model: **DECISION-READY, NOT APPROVED**. Overlap conclusion:
**PRESERVE AS FACT; HANDLE DEPENDENCE DOWNSTREAM UNLESS SCIENTIFIC SELECTION
AUTHORITY EXPLICITLY CHANGES THE EVIDENCE SET**.
