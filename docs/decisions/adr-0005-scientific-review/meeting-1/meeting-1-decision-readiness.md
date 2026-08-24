# Meeting 1 Decision Readiness

- Meeting: Claim, Estimand, Candidate Outcome, and Direction
- Preparation status: **COMPLETE**
- Decisions approved: **NONE**
- Future confirmation outcomes accessed: **NO**
- Implementation gate: **CLOSED**

## Readiness vocabulary

- `READY_FOR_FORMAL_REVIEW`
- `BLOCKED_BY_AUTHORITY_GAP`
- `BLOCKED_BY_SCIENTIFIC_CHOICE`
- `ALREADY_FROZEN_BY_EXISTING_AUTHORITY`

`ALREADY_FROZEN_BY_EXISTING_AUTHORITY` is used only when an accepted authority
fully specifies the decision and its identity owner.

## Decision table

| decision | current authority | remaining scientific choice | dependencies | readiness |
|---|---|---|---|---|
| D02 — Mathematical definition of θc | ADR-0004 requires a separately frozen estimand but defines no formula | Population unit, weighting, interpretation, and relationship to candidate outcome | D03, D04, D05, D06; later inference validity | BLOCKED_BY_SCIENTIFIC_CHOICE |
| D03 — Observation-level candidate outcome | Historical validation consumed generic `outcome_value`; confirmation manifest binds no generator, horizon, direction, or transformation | Select and justify a canonical candidate-aligned outcome without using historical effect magnitudes | Candidate-to-mask provenance, D04, horizon and outcome authority | BLOCKED_BY_AUTHORITY_GAP |
| D04 — Candidate direction canonical owner | ADR-0004 prohibits direction change but explicitly defers direction inventory; current manifest is SHA-only | Choose canonical owner and approve outcome-independent direction mapping | Candidate identity-to-mask mapping, D03, hypothesis direction | BLOCKED_BY_AUTHORITY_GAP |
| D05 — Within-month aggregation | No accepted monthly evidence or aggregation authority exists | Select location/aggregation functional and support interaction | D03, missingness, support, numeric representation | BLOCKED_BY_SCIENTIFIC_CHOICE |
| D06 — Across-month aggregation | Historical validation pooled event outcomes; ADR-0004 does not authorize that as confirmation aggregation | Select month weighting and target temporal population | D02, D05, support/missingness, dependence model | BLOCKED_BY_SCIENTIFIC_CHOICE |

## Authority conclusions

### D02

Historical mean-like fields establish provenance only. They do not freeze the
confirmation estimand.

### D03

The field `outcome_value` is generic and admits multiple scientific meanings.
The reviewed confirmation contracts do not identify which meaning belongs to
each frozen candidate.

### D04

Direction is absent from the confirmation manifest and is not safely derivable
from the reviewed accepted authority.

### D05

Historical event/year summaries do not define a monthly confirmation
aggregation.

### D06

Historical pooled event weighting is an exploratory implementation choice, not
a frozen future month-weighting rule.

## Contradiction recorded

ADR-0004 requires that candidate identities, directions, and masks not change,
but the current confirmation manifest and execution contract preserve only
identity membership, not a verifiable mask/direction/outcome inventory.

This is an authority gap to resolve before confirmation preregistration, not a
reason to infer direction or outcome semantics from future data.

## Final readiness

```text
D02: BLOCKED_BY_SCIENTIFIC_CHOICE
D03: BLOCKED_BY_AUTHORITY_GAP
D04: BLOCKED_BY_AUTHORITY_GAP
D05: BLOCKED_BY_SCIENTIFIC_CHOICE
D06: BLOCKED_BY_SCIENTIFIC_CHOICE

Scientific decisions approved: NONE
ADR-0005 status changed:       NO
Implementation gate:           CLOSED
```
