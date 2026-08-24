# D03 and D04 Authority Gap Analysis

- Status: **GAPS CONFIRMED — DECISIONS NOT APPROVED**

## D03 — Observation-level candidate outcome

### Current ambiguity

D03 currently combines two different questions:

1. Which observations belong to candidate `c`?
2. What response variable is measured on those observations for confirmation?

Historical code answers the first question with an exact conjunction mask over
candidate predicates. It answers the second only through a generic
`outcome_value` field whose generator, direction, horizon, and transformation
are not bound by the confirmation manifest.

### Candidate observation-selection semantics

Required facts include:

- SHA candidate to canonical predicate mapping;
- feature names, values, and typed equality semantics;
- transformation/bucket identities;
- logical conjunction semantics;
- observation universe and signal-event eligibility; and
- treatment of unavailable feature values.

These facts define the mask and belong in or under the Candidate Semantic Core.

### Confirmation observation-level outcome semantics

Required facts include:

- response variable;
- direction alignment;
- horizon or path rule;
- price and timestamp convention;
- normalization;
- non-finite/missing outcome treatment; and
- candidate-to-outcome mapping.

These facts may be candidate semantic facts or statistical-contract facts,
depending on the formal meaning assigned to the candidate.

### Decomposition recommendation

```text
D03 decomposition recommended: YES
```

Proposed conceptual decomposition, without changing the registry yet:

- **D03a — Candidate Observation Selection Authority**
- **D03b — Confirmation Observation-Level Outcome Definition**

D03a is blocked by missing SHA-to-predicate authority. D03b is blocked by a
scientific ownership and outcome-definition decision.

## D04 — Candidate direction canonical owner

### Direction facts currently present

- event-level `SignalEvent.direction`;
- generator-level `trade_direction` for triple-barrier outcomes;
- unaligned forward-return outcome implementation;
- descriptive temporal `reference_direction`; and
- ADR-0004's prohibition on changing candidate direction after exposure.

### How direction was produced

The repository contains multiple direction-bearing mechanisms. No accepted
authority demonstrates which mechanism determines direction for each of the
374 confirmation candidates.

### Explicit or inferred

Direction is explicit in some historical event/generator objects but absent
from candidate names, the reviewed candidate configuration, and the
confirmation manifest. Candidate-level direction would therefore require an
unapproved mapping or derivation.

### Outcome dependence

Repository evidence does not establish whether a single candidate direction
rule was fixed before Generation 1 outcome inspection or inferred from
historical effect sign. This must be reported as ambiguous, not repaired.

### Exact reconstruction

Exact reconstruction is not currently possible from the SHA-only manifest.
Historical artifacts may provide pieces of provenance, but no accepted
complete mapping and derivation rule was identified.

### Normative meaning of ADR-0004

ADR-0004 is sufficient to prohibit changing a direction once a valid direction
inventory has been preregistered. It is not sufficient to determine what the
direction value is. The ADR explicitly defers candidate direction and mask
inventories.

Therefore, “preserve direction” is a constraint on future authority, not a
complete existing direction authority.

### Required future binding

The eventual authority must bind:

- candidate identity;
- mask/semantic identity;
- direction value or canonical derivation;
- direction provenance;
- whether direction is intrinsic or historically outcome-derived;
- hypothesis direction;
- outcome alignment identity; and
- statistical contract identity.

No carrier is created and no direction is chosen in this review.

## Exact blockers

### D03 blockers

- missing SHA-to-canonical-candidate mapping;
- missing confirmation mask authority;
- ambiguous outcome generator;
- missing horizon and transformation authority;
- unresolved candidate/outcome ownership boundary; and
- no approved observation-level response variable.

### D04 blockers

- no canonical direction inventory;
- no accepted determination rule;
- ambiguous historical outcome dependence;
- no direction provenance identity;
- no binding from direction to candidate SHA and mask; and
- no accepted owner for direction facts.

## Status

```text
D03: BLOCKED_BY_AUTHORITY_GAP and SCIENTIFIC DECOMPOSITION
D04: BLOCKED_BY_AUTHORITY_GAP
```
